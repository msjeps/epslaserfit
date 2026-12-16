package fr.laserfit.app

import android.Manifest
import android.annotation.SuppressLint
import android.content.ContentValues
import android.content.Context
import android.content.pm.ActivityInfo
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.provider.MediaStore
import android.util.Log
import android.view.WindowManager
import android.webkit.JavascriptInterface
import android.webkit.JsPromptResult
import android.webkit.JsResult
import android.webkit.PermissionRequest
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.EditText
import android.widget.Toast
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.content.ContextCompat
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.webkit.ServiceWorkerClientCompat
import androidx.webkit.ServiceWorkerControllerCompat
import androidx.webkit.WebSettingsCompat
import androidx.webkit.WebViewAssetLoader
import androidx.webkit.WebViewFeature
import java.io.File
import java.io.FileOutputStream

class MainActivity : AppCompatActivity() {

    private lateinit var webView: WebView
    val androidDownload = AndroidDownload()

    /** Demande caméra en attente (scan des QR d'équipes) pendant que Android demande la permission. */
    private var pendingCameraRequest: PermissionRequest? = null

    private val cameraPermissionLauncher =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
            val req = pendingCameraRequest
            pendingCameraRequest = null
            if (req != null) {
                if (granted) req.grant(arrayOf(PermissionRequest.RESOURCE_VIDEO_CAPTURE)) else req.deny()
            }
        }

    private companion object {
        const val APP_HOST = "appassets.androidplatform.net"
        const val MAX_EXPORT_CHARS = 5_000_000

        /** Nom de fichier sûr : pas de chemin (../), caractères limités, extension .csv. */
        fun sanitizeFilename(raw: String): String {
            var name = File(raw.replace('\\', '/')).name
                .replace(Regex("[^\\p{L}\\p{N}._-]"), "_")
                .trimStart('.', '_')
                .take(80)
            if (name.isEmpty()) name = "LaserFit_export"
            if (!name.lowercase().endsWith(".csv")) name += ".csv"
            return name
        }
    }

    inner class AndroidDownload {
        @JavascriptInterface
        fun downloadFile(content: String, rawFilename: String, rawMimeType: String) {
            // Les arguments viennent du JS : on ne leur fait pas confiance (chemin, type, taille)
            val filename = sanitizeFilename(rawFilename)
            val mimeType = if (rawMimeType == "text/plain") "text/plain" else "text/csv"
            if (content.length > MAX_EXPORT_CHARS) {
                runOnUiThread {
                    Toast.makeText(applicationContext, "Erreur export : fichier trop volumineux", Toast.LENGTH_LONG).show()
                }
                return
            }
            try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    // Android 10+ : MediaStore, aucune permission nécessaire
                    val values = ContentValues().apply {
                        put(MediaStore.Downloads.DISPLAY_NAME, filename)
                        put(MediaStore.Downloads.MIME_TYPE, mimeType)
                        put(MediaStore.Downloads.IS_PENDING, 1)
                    }
                    val resolver = applicationContext.contentResolver
                    val uri = resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)
                    if (uri != null) {
                        resolver.openOutputStream(uri)?.use { stream ->
                            stream.write(content.toByteArray(Charsets.UTF_8))
                        }
                        values.clear()
                        values.put(MediaStore.Downloads.IS_PENDING, 0)
                        resolver.update(uri, values, null, null)
                        runOnUiThread {
                            Toast.makeText(applicationContext, "Fichier enregistré : $filename", Toast.LENGTH_LONG).show()
                        }
                    } else {
                        Log.e("LaserFit", "MediaStore insert returned null URI pour $filename")
                        runOnUiThread {
                            Toast.makeText(applicationContext, "Erreur export : impossible de créer le fichier", Toast.LENGTH_LONG).show()
                        }
                    }
                } else {
                    // Android 6-9 : écriture directe dans Downloads publics
                    val downloadsDir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS)
                    if (!downloadsDir.exists()) downloadsDir.mkdirs()
                    val file = File(downloadsDir, filename)
                    FileOutputStream(file).use { stream ->
                        stream.write(content.toByteArray(Charsets.UTF_8))
                    }
                    runOnUiThread {
                        Toast.makeText(applicationContext, "Fichier enregistré : $filename", Toast.LENGTH_LONG).show()
                    }
                }
            } catch (e: Exception) {
                Log.e("LaserFit", "Erreur export CSV : ${e.message}", e)
                runOnUiThread {
                    Toast.makeText(applicationContext, "Erreur export : ${e.message}", Toast.LENGTH_LONG).show()
                }
            }
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        // Verrouille l'orientation en portrait (runtime)
        requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_PORTRAIT

        // L'écran ne doit jamais se mettre en veille pendant une séance
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)

        // Debug : permet de voir si l'Activity est recréée
        Log.d("LaserFit", "onCreate called")

        setContentView(R.layout.activity_main)
        webView = findViewById(R.id.webView)

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                // La page décide : fermer une fenêtre, ignorer, ou demander confirmation avant de quitter
                webView.evaluateJavascript(
                    "(window.__androidBack ? window.__androidBack() : 'exit')"
                ) { result ->
                    when (result?.trim('"')) {
                        "handled" -> Unit
                        "confirm" -> confirmQuit()
                        else -> finish()
                    }
                }
            }
        })

        val assetLoader = WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        webView.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest) =
                assetLoader.shouldInterceptRequest(request.url)

            // Le pont JS AndroidDownload ne doit être joignable que depuis les pages de l'app :
            // toute navigation vers un autre hôte (ou un autre schéma) est refusée.
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                val url = request.url
                val internal = url.scheme == "https" && url.host == APP_HOST
                if (!internal) Log.w("LaserFit", "Navigation bloquée : $url")
                return !internal
            }
        }

        // WebChromeClient : active prompt()/confirm()/alert() via dialogues Android natifs
        // Sans ça, ces APIs JS sont silencieusement bloquées par WebView (retour null/false immédiat)
        webView.webChromeClient = object : WebChromeClient() {
            // Caméra : seulement pour les pages de l'app, et uniquement la vidéo (jamais le micro)
            override fun onPermissionRequest(request: PermissionRequest) {
                val videoOnly = request.resources.isNotEmpty() &&
                    request.resources.all { it == PermissionRequest.RESOURCE_VIDEO_CAPTURE }
                if (!videoOnly || request.origin.host != APP_HOST) {
                    request.deny()
                    return
                }
                if (ContextCompat.checkSelfPermission(this@MainActivity, Manifest.permission.CAMERA)
                    == PackageManager.PERMISSION_GRANTED
                ) {
                    request.grant(arrayOf(PermissionRequest.RESOURCE_VIDEO_CAPTURE))
                } else {
                    pendingCameraRequest?.deny()
                    pendingCameraRequest = request
                    cameraPermissionLauncher.launch(Manifest.permission.CAMERA)
                }
            }

            override fun onJsAlert(
                view: WebView?,
                url: String?,
                message: String?,
                result: JsResult?
            ): Boolean {
                AlertDialog.Builder(this@MainActivity)
                    .setTitle("LaserFit")
                    .setMessage(message ?: "")
                    .setPositiveButton("OK") { _, _ -> result?.confirm() }
                    .setCancelable(false)
                    .setOnDismissListener { result?.cancel() }
                    .show()
                return true
            }

            override fun onJsConfirm(
                view: WebView?,
                url: String?,
                message: String?,
                result: JsResult?
            ): Boolean {
                AlertDialog.Builder(this@MainActivity)
                    .setTitle("LaserFit")
                    .setMessage(message ?: "")
                    .setPositiveButton("OK") { _, _ -> result?.confirm() }
                    .setNegativeButton("Annuler") { _, _ -> result?.cancel() }
                    .setCancelable(false)
                    .setOnDismissListener { result?.cancel() }
                    .show()
                return true
            }

            override fun onJsPrompt(
                view: WebView?,
                url: String?,
                message: String?,
                defaultValue: String?,
                result: JsPromptResult?
            ): Boolean {
                val input = EditText(this@MainActivity).apply {
                    setText(defaultValue ?: "")
                    setSelection(text.length)
                }
                val padding = (16 * resources.displayMetrics.density).toInt()
                AlertDialog.Builder(this@MainActivity)
                    .setTitle("LaserFit")
                    .setMessage(message ?: "")
                    .setView(input, padding, padding / 2, padding, 0)
                    .setPositiveButton("OK") { _, _ -> result?.confirm(input.text.toString()) }
                    .setNegativeButton("Annuler") { _, _ -> result?.cancel() }
                    .setCancelable(false)
                    .setOnDismissListener { result?.cancel() }
                    .show()
                // Focus + clavier
                input.requestFocus()
                return true
            }
        }

        val settings = webView.settings
        settings.javaScriptEnabled = true
        settings.domStorageEnabled = true
        settings.allowFileAccess = false
        settings.allowContentAccess = false
        settings.cacheMode = android.webkit.WebSettings.LOAD_DEFAULT
        settings.setSupportMultipleWindows(false)
        settings.javaScriptCanOpenWindowsAutomatically = false
        settings.setSupportZoom(false)

        webView.addJavascriptInterface(androidDownload, "AndroidDownload")

        if (WebViewFeature.isFeatureSupported(WebViewFeature.SAFE_BROWSING_ENABLE)) {
            WebSettingsCompat.setSafeBrowsingEnabled(settings, true)
        }

        if (WebViewFeature.isFeatureSupported(WebViewFeature.SERVICE_WORKER_BASIC_USAGE)) {
            val swController = ServiceWorkerControllerCompat.getInstance()
            swController.setServiceWorkerClient(object : ServiceWorkerClientCompat() {
                override fun shouldInterceptRequest(request: WebResourceRequest) =
                    assetLoader.shouldInterceptRequest(request.url)
            })
        }

        if (savedInstanceState != null) {
            webView.restoreState(savedInstanceState)
        } else {
            webView.loadUrl("https://appassets.androidplatform.net/assets/index.html")
        }
    }

    /** Demande confirmation avant de quitter quand une séance est en cours (elle est sauvegardée). */
    private fun confirmQuit() {
        AlertDialog.Builder(this)
            .setTitle("Quitter LaserFit ?")
            .setMessage("La séance en cours est sauvegardée : vous pourrez la reprendre à la prochaine ouverture.")
            .setPositiveButton("Quitter") { _, _ ->
                // On laisse la page écrire sa sauvegarde avant de fermer
                webView.evaluateJavascript("window.__persistSession && window.__persistSession()") { finish() }
            }
            .setNegativeButton("Rester", null)
            .show()
    }

    private fun hideSystemBars() {
        val controller = WindowCompat.getInsetsController(window, window.decorView)
        controller.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        controller.hide(WindowInsetsCompat.Type.systemBars())
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        // Mode immersif : à ré-appliquer à chaque retour de focus (dialogues, clavier, notifications)
        if (hasFocus) hideSystemBars()
    }

    override fun onPause() {
        // Sauvegarde de la séance dès que l'app passe en arrière-plan
        webView.evaluateJavascript("window.__persistSession && window.__persistSession()", null)
        super.onPause()
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        webView.saveState(outState)
    }
}
