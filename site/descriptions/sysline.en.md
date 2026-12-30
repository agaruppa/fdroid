# SysLine

> **Tiny zero-permission home-screen widget with live RAM, CPU, battery & storage stats**

![SysLine icon](icon.png)

## Summary

Ultra-lightweight (~1.7 MB) home-screen widget and live System Info dashboard displaying RAM, storage, CPU load/frequency, battery, uptime, alarm, and traffic — with zero permissions, zero internet access, and Minis Launcher font & theme sync.

## Overview

SysLine is a minimalist Android home-screen widget that places clean, readable system telemetry right where you want it—without clutter, background drain, or a single Android permission. Built purely on the Android SDK with zero Gradle dependencies and no internet permission, it reads only standard values exposed by the OS.

Pair it with Minis Launcher and SysLine automatically mirrors both the launcher's typeface (verified by SHA-256) and day/night polarity. On its own, it ships with six high-craft SIL OFL fonts (Inter, Nunito, Jost, Poppins, Literata, Atkinson Hyperlegible), a live preview in settings, and a detailed System Info dashboard accessible with a single tap.

## Key Features

- 12 toggleable telemetry fields: RAM used/total, free RAM, internal & SD storage free, CPU load & frequency, battery level & temperature, traffic since boot, uptime, time, and next alarm
- Zero Android permissions and zero network access — 100% private, offline, and dependency-free (~1.7 MB APK)
- Automatic typeface and day/night theme synchronization with Minis Launcher, plus 6 bundled SIL OFL 1.1 fonts with live picker preview
- Fine-grained layout controls: resizable widget, text size 12–20 sp, left/center/right alignment, and horizontal shift (−24 to +24 dp)
- Live System Info window showing RAM/ZRAM breakdown, per-core CPU frequencies, battery voltage/current/wattage/health, and storage
- Configurable single-tap action (open System Info, refresh, open settings, or launch any app); double tap and right edge open settings

## Screenshots

| Screen | Description |
|---|---|
| `screenshots/01-widget-home.png` | Compact live system-stats widget seamlessly integrated into the home screen |
| `screenshots/02-settings-preview.png` | Settings hub with real-time widget preview and quick access to System Info |
| `screenshots/03-system-info.png` | Live System Info window: RAM/ZRAM, per-core CPU, battery health, power & storage |
| `screenshots/04-appearance.png` | Appearance controls: bundled & Minis Launcher fonts, text size, shift, alignment and theme |

## Download & Links

- **GitHub Repository:** https://github.com/agaruppa/sysline
- **Latest Release (APK):** https://github.com/agaruppa/sysline/releases/latest
- **Issue Tracker:** https://github.com/agaruppa/sysline/issues
- **F-Droid Repository URL:** `https://agaruppa.github.io/fdroid/repo`
- **F-Droid Repo Page:** https://agaruppa.github.io/fdroid/
- **F-Droid Signing Key (SHA-256):** `5E:EE:D6:29:49:82:2A:EE:D2:70:74:DF:33:27:EC:41:A0:D9:03:10:59:EF:56:C8:E2:16:B6:88:A7:E1:0D:EF`
- **Obtainium:** add `https://github.com/agaruppa/sysline` directly

## Technical Details

- **Package ID:** `com.minis.sysline`
- **Latest Version:** `4.8` (versionCode `12`)
- **Minimum Android:** Android 8.0+ (API 26)
- **License:** `GPL-3.0-only` (100% FOSS, no ads, no trackers)
- **Categories:** System, Widgets
- **Tech Stack:** Pure Java / Android SDK (no Gradle, no AndroidX, zero dependencies, zero permissions)
