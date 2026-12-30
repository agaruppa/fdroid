# Minis Weather

> **Open-source weather with interactive 10-day charts, live GeoMet radar & ECCC alerts**

![Minis Weather icon](icon.png)

## Summary

Fast, zero-bloat Android weather app powered by Open-Meteo and Environment Canada (ECCC): interactive multi-day charts, visual gauges, animated radar layers, outdoor work windows, and a customizable home-screen widget.

## Overview

Minis Weather delivers detailed, accurate weather forecasting with a crisp, unified Minis App Suite interface and zero ads or accounts. Built directly on the Android SDK without heavy third-party frameworks, it opens instantaneously and stays light on battery and storage (~2.7 MB).

Worldwide forecasts come from Open-Meteo, while Canadian locations automatically gain official Environment and Climate Change Canada (ECCC) weather alerts, citypage station forecasts, AQHI air quality, and animated GeoMet WMS radar with 1-hour precipitation extrapolation, wind, gusts, lightning density, and alert polygons. Includes configurable outdoor/roofing work windows based on gust and rain thresholds.

## Key Features

- 10-day forecast and interactive touch charts for temperature, feels like, wind & gusts, precipitation, UV, humidity, dew point, pressure, and visibility
- Visual gauges: solar arc (sunrise/sunset), moon phase, circular barometer with trend, UV/AQHI spectrum bars, and wind compass
- Live ECCC GeoMet WMS radar & map layers (rain/snow radar with 1h forecast extrapolation, wind, gusts, precip, lightning, alerts) + tap-to-inspect point values
- Official Environment Canada (ECCC) weather alert banners with full details and nearest station bulletins alongside worldwide Open-Meteo coverage
- Configurable Outside Work Windows (gust & precipitation probability thresholds) plus upcoming rain notifications
- SysLine-style customizable home-screen widget with live preview, scalable Manila-style condition icons, Canadian metric / US imperial units, and automatic Minis Launcher theme sync

## Screenshots

| Screen | Description |
|---|---|
| `screenshots/01-home.png` | Current weather, hourly strip, outside work window indicator and 10-day forecast |
| `screenshots/02-details-gauges.png` | Visual gauges: solar arc, moon phase, UV spectrum, barometer and official ECCC station data |
| `screenshots/03-day-charts.png` | Interactive multi-day charts for temperature, feels like, wind, precipitation and UV |
| `screenshots/04-radar-map.png` | Live ECCC GeoMet animated radar and weather map layers with point inspection |
| `screenshots/05-settings.png` | Two-level Settings hub with widget preview, radar options, work thresholds and theme sync |

## Download & Links

- **GitHub Repository:** https://github.com/agaruppa/minis-weather
- **Latest Release (APK):** https://github.com/agaruppa/minis-weather/releases/latest
- **Issue Tracker:** https://github.com/agaruppa/minis-weather/issues
- **F-Droid Repository URL:** `https://agaruppa.github.io/fdroid/repo`
- **F-Droid Repo Page:** https://agaruppa.github.io/fdroid/
- **F-Droid Signing Key (SHA-256):** `5E:EE:D6:29:49:82:2A:EE:D2:70:74:DF:33:27:EC:41:A0:D9:03:10:59:EF:56:C8:E2:16:B6:88:A7:E1:0D:EF`
- **Obtainium:** add `https://github.com/agaruppa/minis-weather` directly

## Technical Details

- **Package ID:** `com.minis.weather`
- **Latest Version:** `1.0.28` (versionCode `29`)
- **Minimum Android:** Android 8.0+ (API 26)
- **License:** `GPL-3.0-only` (100% FOSS, no ads, no trackers)
- **Categories:** Weather, Navigation
- **Tech Stack:** Pure Java / Android SDK (no Gradle, zero trackers), Leaflet 1.9.4, Open-Meteo & ECCC GeoMet APIs
