# Qui Suis-Je ?

Jeu de devinettes Android (Kotlin, Jetpack Compose, Material 3). Interface en français.

## Compiler

Prérequis : JDK 17+ et Android SDK 35.

```bash
./gradlew testDebugUnitTest assembleDebug
```

L’APK debug est produit dans `app/build/outputs/apk/debug/app-debug.apk`.

## Portraits

Chaque personnage a une URL d’image distante dans `assets/database.json` (AniList, Jikan ou Wikipédia). L’application affiche le portrait tout de suite, puis Coil le met en cache. Aucune image n’est embarquée dans l’APK.

## Modes

- **Sur le front** : paysage, téléphone sur le front. Incliner vers le bas ou toucher la droite = Trouvé. Incliner vers le haut ou toucher la gauche = Passer.
- **Face à face** : portrait, boutons Passer et Trouvé !.
