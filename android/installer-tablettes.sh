#!/bin/bash
# Installe LaserFit sur toutes les tablettes branchées en USB (débogage USB autorisé).
# Usage : ./installer-tablettes.sh [chemin/vers/LaserFit.apk]
# Lancer le script, puis valider « Installer quand même » sur chaque tablette si demandé
# (écran déverrouillé). Les installations partent en parallèle.

ADB="$HOME/Library/Android/sdk/platform-tools/adb"
APK="${1:-$(dirname "$0")/app/release/LaserFit-2.3-release.apk}"
PKG="fr.laserfit.app"

[ -x "$ADB" ] || { echo "adb introuvable : $ADB"; exit 1; }
[ -f "$APK" ] || { echo "APK introuvable : $APK"; exit 1; }

"$ADB" start-server >/dev/null 2>&1
SERIALS=$("$ADB" devices | awk 'NR>1 && $2=="device" {print $1}')
[ -n "$SERIALS" ] || { echo "Aucune tablette détectée (débogage USB autorisé ? câble de données ?)"; exit 1; }

echo "APK : $APK"
echo "Tablettes détectées : $(echo "$SERIALS" | wc -l | tr -d ' ')"
TMP=$(mktemp -d)

for S in $SERIALS; do
  (
    MODEL=$("$ADB" -s "$S" shell getprop ro.product.model | tr -d '\r')
    OUT=$("$ADB" -s "$S" install -r "$APK" 2>&1 | tr -d '\r' | tail -1)
    VER=$("$ADB" -s "$S" shell dumpsys package "$PKG" 2>/dev/null | awk -F= '/versionName/ {print $2; exit}' | tr -d '\r')
    echo "$S ($MODEL) : $OUT [version installée : ${VER:-aucune}]" > "$TMP/$S"
  ) &
done
wait

echo
echo "===== Résultat ====="
cat "$TMP"/* 2>/dev/null
rm -rf "$TMP"
