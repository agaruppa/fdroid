# Minis Photo

> **Open-source gallery: photo and video grid, a built-in annotation editor and private vault — no ads, no trackers, no network permission**

![Minis Photo icon](icon.png)

## Summary

A fast gallery in the Minis App Suite style: photo and video viewing, albums and folders, batch operations, a built-in editor with pen, arrows, text and blur, a private vault, trash, duplicate finder, memories and a home-screen widget.

## In detail

Minis Photo is a fork of the open-source iris-gallery (Apache-2.0) brought into the Minis App Suite style: the palette comes from Minis Launcher, settings are two-level, the UI is translated into 14 languages. Written in Kotlin and Jetpack Compose (Material 3); video plays through Media3, images load through Coil 3.

The app has no `INTERNET` permission at all — it cannot send anything out or show ads: everything works only with local files on the device and SD card.

On top of the original, a full audit was carried out and 124 of 125 findings were fixed (21 critical, 51 high): vault and AppLock bypass from third-party apps, re-locking on app switch, atomic editor export, broken MP4 faststart, OOM on large images, memory leaks, and Vault storage weaknesses (encrypted index, obfuscated names, zip-bomb protection). One known item stays open: stream encryption of the vault media files themselves is still to come.

## Key features

- Photo and video viewing: zoomable grid, date grouping, RAW, AVIF, panoramas, Motion Photo, pinch zoom and panning
- Albums and folders: folder filter ("include only" / "exclude"), folder browser with move, copy and rename
- Batch operations: drag selection, select all, rename, delete, copy/move, share
- Built-in editor: crop, rotate, pen, arrows, shapes, text, blur and censor, eraser, undo/redo, export with EXIF and a copy next to the original
- Private vault with PIN and biometrics, AppLock that re-locks on app switch, `FLAG_SECURE`
- Trash with restore, duplicate finder, memories, backups, home-screen widget
- Minis Launcher theme (light and dark), 14 languages

## Screenshots

| File | Description |
|---|---|
| `screenshots/01-media.png` | Media tab: date-grouped grid, search, folder filter and settings in the top bar; bottom navigation — Media, Albums, Favourites, Library |
| `screenshots/02-albums.png` | Albums with filter chips (All / Camera & system / Apps / Video) — the active chip is filled, not just outlined |
| `screenshots/03-library.png` | Library tab: memories, duplicates, vault, trash, editor, formats, folders |
| `screenshots/04-settings.png` | Two-level settings in the Minis App Suite style (Minis Photo 1.0.5, Apache-2.0) |
| `screenshots/05-language.png` | App language picker: system default plus 14 languages |

## Download and links

- **GitHub repository:** https://github.com/agaruppa/minis-photo
- **Latest release (APK):** https://github.com/agaruppa/minis-photo/releases/latest
- **Issue tracker:** https://github.com/agaruppa/minis-photo/issues
- **F-Droid repository URL:** `https://agaruppa.github.io/fdroid/repo`
- **F-Droid repository page:** https://agaruppa.github.io/fdroid/
- **App page:** https://agaruppa.github.io/fdroid/minis-photo/
- **F-Droid signing key fingerprint (SHA-256):** `5E:EE:D6:29:49:82:2A:EE:D2:70:74:DF:33:27:EC:41:A0:D9:03:10:59:EF:56:C8:E2:16:B6:88:A7:E1:0D:EF`
- **Obtainium:** add `https://github.com/agaruppa/minis-photo` directly

## Technical details

- **Package ID:** `io.github.agaruppa.minisphoto`
- **Current version:** `1.0.5` (versionCode `6`)
- **Minimum Android:** Android 8.0+ (API 26), targetSdk 35
- **License:** `Apache-2.0` (open source, fork of iris-gallery; no ads, no trackers, no INTERNET permission)
- **Categories:** Photography, Gallery
- **Tech stack:** Kotlin, Jetpack Compose, Material 3, Media3, Coil 3, ExifInterface
- **APK size:** ~9 MB
