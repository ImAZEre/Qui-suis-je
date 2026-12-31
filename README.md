# Qui Suis-Je ?

Jeu de devinettes Android (Kotlin, Jetpack Compose, Material 3). Interface en français.

## Compiler

Prérequis : JDK 17+ et Android SDK 35.

```bash
./gradlew testDebugUnitTest assembleDebug
```

L’APK debug est produit dans `app/build/outputs/apk/debug/app-debug.apk`.

## Modes

- **Sur le front** : paysage, téléphone sur le front. Incliner vers le bas ou toucher la droite = Trouvé. Incliner vers le haut ou toucher la gauche = Passer.
- **Face à face** : portrait, boutons Passer et Trouvé !.
