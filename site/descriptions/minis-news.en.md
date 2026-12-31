# Minis News

> **Magazine-style RSS/Atom reader with full-text extraction, AI translation and tracked news topics**

![Minis News icon](icon.png)

## Summary

Clean, Flipboard-inspired offline RSS & Atom reader built with Jetpack Compose: magazine and card layouts, built-in full-text extractor & ad stripper, AI translation, tracked news topics with a living chronicle, FTS4 full-text search, OPML sync, and fullscreen reading.

## Overview

Minis News is a modern, self-contained RSS 2.0 / Atom 1.0 / RDF reader designed for fast, pleasant daily reading without third-party cloud accounts. Its magazine view highlights rich cover imagery in a clean Material 3 layout with dynamic Material You colors or automatic Minis Launcher theme sync.

Under the hood, Minis News pairs an 8-thread OkHttp feed refresher (with ETag/304 caching and automatic feed discovery from site URLs) with a custom in-app full-text extractor (JSON-LD and AMP fallbacks included), in-memory session cookies for sites that redirect, a rule-based ad stripper, and optional one-pass AI translation & article cleanup via any OpenAI-compatible provider. The RSS and HTML parsers are hardened against malformed markup and unusual namespaces, and RSS descriptions now render correctly.

## Key Features

- Magazine, card, and compact layouts with customizable corner radius, day grouping, unread/starred filters, and per-feed daily quotas
- Built-in full-text article extractor and ad stripper (jsoup) plus true fullscreen reading mode and configurable swipe gestures
- One-tap AI translation & cleanup for headlines and full articles using configurable OpenAI-compatible endpoints and models; headlines are translated during background feed refresh
- **Tracked news topics:** open an article and pick “Track topic” — the app searches public news (Bing News, Google News) and your own RSS feeds, AI picks only genuinely new facts and maintains a living “Topic chronicle” with dates and links; Markdown export and a daily push notification that jumps straight to the topic
- Articles read during the current session stay in the Unread filter until you leave it, and marking as read can be undone from the snackbar
- Instant offline SQLite FTS4 full-text search with feed, folder, starred, and date filters plus saved searches
- Full OPML import/export (from file or clipboard), folder organization and sorting, WorkManager background refresh, and Markdown article export
- Material You dynamic palette & Minis Launcher theme sync, JSON settings backup, and zero tracking

## Download & Links

- **GitHub Repository:** https://github.com/agaruppa/minisnews
- **Latest Release (APK):** https://github.com/agaruppa/minisnews/releases/latest
- **Issue Tracker:** https://github.com/agaruppa/minisnews/issues
- **F-Droid Repository URL:** `https://agaruppa.github.io/fdroid/repo`
- **F-Droid Repo Page:** https://agaruppa.github.io/fdroid/
- **F-Droid Signing Key (SHA-256):** `5E:EE:D6:29:49:82:2A:EE:D2:70:74:DF:33:27:EC:41:A0:D9:03:10:59:EF:56:C8:E2:16:B6:88:A7:E1:0D:EF`
- **Obtainium:** add `https://github.com/agaruppa/minisnews` directly

## Technical Details

- **Package ID:** `io.github.agaruppa.minisnews`
- **Latest Version:** `0.1.12` (versionCode `13`)
- **Minimum Android:** Android 11+ (API 30)
- **License:** `GPL-3.0-only` (100% FOSS, no ads, no trackers)
- **Categories:** News & Magazines, Reading
- **Tech Stack:** Kotlin, Jetpack Compose, Material 3, Room + FTS4, OkHttp, Coil 3, jsoup
