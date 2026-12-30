# Minis Launcher

> **Minimalist, fast one-handed Android launcher**

![Minis Launcher icon](icon.png)

## Summary

Lightweight Kotlin & Jetpack Compose launcher with a vertical favorites list, GPU wave A–Z rail, ranked fuzzy search, widget carousel, folders, timeline, and system-wide theme sync for the Minis App Suite.

## Overview

Minis Launcher is a fast, distraction-free home screen for Android designed around effortless one-handed use. Instead of cluttered grids of icons, it puts your favorite apps, folders, and a swipeable widget carousel right under your thumb, paired with a fluid GPU-accelerated A–Z wave rail and instant fuzzy search.

It also serves as the visual hub of the Minis App Suite: other Minis apps (Weather, News, SysLine, Wiki, CRM, Sync) automatically synchronize their color palette, light/dark polarity, and custom font with Minis Launcher via its local theme provider. Built completely open source under GPL-3.0-only with zero ads, zero telemetry, and full local backup & restore.

## Key Features

- Vertical favorites list & GPU wave A–Z rail with letter magnification, haptic ticks, and left-hand mode
- Instant fuzzy search with diacritic-aware matching, frequent results, app shortcuts, built-in calculator, and optional contacts/web handoff
- Swipeable Android widget carousel, custom .ttf/.otf fonts, clock styles, calendar & to-do timeline, and bottom media dock
- Floating folder cards, pinned shortcuts, per-app icon overrides, built-in Outline icon pack, and external icon pack (appfilter.xml) support
- Privacy-first in-memory notification badges and inline previews (zero disk persistence) plus dedicated Work Profile & Private Space sections
- Theme & font export provider for all Minis App Suite apps, full local JSON backup & restore, and 5 UI languages (EN, RU, IT, ES, PT-BR)

## Screenshots

| Screen | Description |
|---|---|
| `screenshots/01-home.png` | Home screen with clock, weather, quick chips, SysLine widget and vertical favorites |
| `screenshots/02-folder-card.png` | Floating folder card with quick app access |
| `screenshots/03-timeline.png` | Built-in calendar and daily to-do timeline |
| `screenshots/04-search.png` | Instant ranked fuzzy search across apps, shortcuts and calculator |
| `screenshots/05-settings.png` | Clean two-level Settings hub shared across the Minis App Suite |

## Download & Links

- **GitHub Repository:** https://github.com/agaruppa/minis-launcher
- **Latest Release (APK):** https://github.com/agaruppa/minis-launcher/releases/latest
- **Issue Tracker:** https://github.com/agaruppa/minis-launcher/issues
- **F-Droid Repository URL:** `https://agaruppa.github.io/fdroid/repo`
- **F-Droid Repo Page:** https://agaruppa.github.io/fdroid/
- **F-Droid Signing Key (SHA-256):** `5E:EE:D6:29:49:82:2A:EE:D2:70:74:DF:33:27:EC:41:A0:D9:03:10:59:EF:56:C8:E2:16:B6:88:A7:E1:0D:EF`
- **Obtainium:** add `https://github.com/agaruppa/minis-launcher` directly

## Technical Details

- **Package ID:** `io.github.agaruppa.minislauncher`
- **Latest Version:** `1.0.36` (versionCode `37`)
- **Minimum Android:** Android 8.0+ (API 26)
- **License:** `GPL-3.0-only` (100% FOSS, no ads, no trackers)
- **Categories:** Launcher, Personalization
- **Tech Stack:** Kotlin, Jetpack Compose, Material 3, Room, Hilt
