# Planet Seed Hunter — Android

A tiny surprise for Arma, built by **Mary** and her little sister **Arcia** 🖤

Native Kotlin, pure Android SDK views and Canvas, no external dependencies.
Roll seeded planets, judge rarity (1 in N, tier, reasons), save favourites
on-device, chase contracts, and watch the pixel-art planet with dither bands,
moons, rings and its sun.

## Build

Open `android/` in Android Studio, or with JDK 17 + Android SDK 34:

    gradle assembleDebug

APK lands in `app/build/outputs/apk/debug/app-debug.apk`.
CI does the same in `.github/workflows/android.yml` and uploads the APK.
