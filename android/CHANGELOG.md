# Journal des modifications LaserFit

## 2.8 (2026-12-09, publiée) : caméra refusée, message adapté au scan des équipes
- Le scan distingue caméra refusée (chemin des réglages selon l'appareil et le navigateur), absente et déjà utilisée ; bouton « Réessayer » ; saisie manuelle toujours proposée.
- Cache `laserfit-v28` -> `laserfit-v29`. Publiée : site `fe34bbd`, Release `v2.8` (`LaserFit.apk` + `laserfit-eps.pdf`), versionCode 10, même certificat que la 2.7 (v1 + v2 vérifiées), SHA-256 APK `143dc3f41dadc21d44b10eb9689067d855f1d10dc3df033d821808cc7e0c63a3`. Testée sur une Lenovo TB-X606F le 2026-12-09 (tout fonctionne). Reste à tester sur iPad réel.

## 2.7 (2026-11-25) : Nouvelle observation, observateur par ligne dans le QR (publiée)
- « Nouvelle observation » ne garde plus que la configuration de la séance (classe, groupe, exercices, durées, distance, son) : le nom du pratiquant **et** celui de l'observateur sont vidés. Bouton renommé « Nouvelle observation » (sans « même observateur »), aide mise à jour.
- Cache `laserfit-v26` -> `laserfit-v27`. Publiée : site `f808b5e`, Release `v2.7` (`LaserFit.apk` + `laserfit-eps.pdf`), versionCode 9, même certificat que la 2.6 (v1 + v2 vérifiées), SHA-256 APK `d26633a280a791bb206f5e95401c988e0bf575b837167d5ec0cecf5f94649e30`. À publier avec SCAN EPS 1.10 (publié avant).
- **Cause trouvée dans le CSV SCAN EPS du 2026-11-25** : l'en-tête du QR portait l'observateur *courant* pour toutes les lignes, donc SCAN EPS réécrivait l'observateur des observations archivées (ex. le 1er pratiquant devenu observateur apparaissait partout). Le QR met désormais l'observateur de la 1re observation en en-tête et `pratiquant|observateur` sur les lignes d'un autre observateur. `SCAN EPS/index.html` lit ce format (rétrocompatible). À publier ensemble (LaserFit puis SCAN EPS, cache à incrémenter).
- Remarque : le QR et le CSV contiennent toutes les observations archivées ; scanner le QR après chaque observation dans SCAN EPS ajoute à nouveau les premiers pratiquants.

## 2026-11-22 : titre SEO (web uniquement)
- `<title>` de `index.html` : « Laser Fit : tir laser et exercices de fitness en EPS » (ancien : « Laser Fit - Entraînement »). Description inchangée, aucune fonction modifiée.
- Service Worker : `CACHE_NAME` `laserfit-v25` -> `laserfit-v26`, pour que les PWA installées rechargent la page.
- Publié sur le site web (`msjeps/epslaserfit`). Pas de nouvelle APK : l'APK 2.6 (versionCode 8) reste la version distribuée ; le nouveau titre sera inclus au prochain build.

## 2.6 (2026-11-05)
- Séance de tirs uniquement possible (« Nombre d'exercices » à 0). Voir `CLAUDE.md` pour l'historique des versions antérieures.
