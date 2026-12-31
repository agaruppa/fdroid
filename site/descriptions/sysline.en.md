# SysLine

> **Tiny home-screen widget with live RAM, CPU, battery & storage stats — plus smart auto-brightness**

![SysLine icon](icon.png)

## Summary

Ultra-lightweight (~1.7 MB) home-screen widget and live System Info dashboard displaying RAM, storage, CPU load/frequency, battery, uptime, alarm, and traffic — no permissions, no internet access, Minis Launcher font & theme sync. Plus an optional smart auto-brightness curve.

## Overview

SysLine is a minimalist Android home-screen widget that places clean, readable system telemetry right where you want it—without clutter, background drain, or a single Android permission. Built purely on the Android SDK with zero Gradle dependencies and no internet permission, it reads only standard values exposed by the OS.

Pair it with Minis Launcher and SysLine automatically mirrors both the launcher's typeface (verified by SHA-256) and day/night polarity. On its own, it ships with six high-craft SIL OFL fonts (Inter, Nunito, Jost, Poppins, Literata, Atkinson Hyperlegible), a live preview in settings, and a detailed System Info dashboard accessible with a single tap.

Version 4.8 adds an optional **smart auto-brightness** controller: a custom ambient-light curve with a configurable dark floor, a sunlight ceiling, an overall brightness shift, response speed, and respect for the manual slider. It turns off the system adaptive brightness while active and restores it when switched off, and the light sensor is paused whenever the screen is off. It needs only the modify-system-settings permission and a foreground notification; everything else keeps working with zero permissions.

## Key Features

- 12 toggleable telemetry fields: RAM used/total, free RAM, internal & SD storage free, CPU load & frequency, battery level & temperature, traffic since boot, uptime, time, and next alarm
- The widget and System Info require zero Android permissions and have no network access — 100% private, offline, and dependency-free (~1.7 MB APK)
- Smart auto-brightness (4.8): a custom lux → brightness curve with a dark floor, sunlight ceiling, curve bias, response speed, and manual-slider respect; system adaptive brightness is disabled while active and restored when off
- Automatic typeface and day/night theme synchronization with Minis Launcher, plus 6 bundled SIL OFL 1.1 fonts with live picker preview
- Fine-grained layout controls: resizable widget, text size 12–20 sp, left/center/right alignment, and horizontal shift (−24 to +24 dp)
- Live System Info window showing RAM/ZRAM breakdown, per-core CPU frequencies, battery voltage/current/wattage/health, and storage
- Configurable single-tap action (open System Info, refresh, open settings, or launch any app); double tap and right edge open settings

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
- **Tech Stack:** Pure Java / Android SDK (no Gradle, no AndroidX, zero dependencies); the widget needs no permissions, smart auto-brightness only asks for system-settings access
