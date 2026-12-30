# Minis Downloader (DM)

> **Open-source multi-threaded download manager with AI agent remote control via MCP**

![Minis Downloader (DM) icon](icon.png)

## Summary

Reliable Android download manager in the unified Minis App Suite style featuring multi-part HTTP/HTTPS downloads, Android SAF folder storage, built-in browser, and an embedded loopback HTTP JSON / MCP API for AI agents.

## Overview

Minis Downloader (DM) is a free, open-source Android download manager reworked in the unified Minis App Suite design (based on the GPL-3.0 Download Navi engine). It handles large files effortlessly with multi-threaded background downloading, pause/resume, automatic retries, speed limits, Wi-Fi-only & battery rules, and privacy-friendly Android Storage Access Framework (SAF) directory selection—no all-files permission required.

Unique to Minis Downloader is its built-in MCP & Agent API: a foreground loopback HTTP JSON control server (127.0.0.1:8799, secured by a 256-bit Bearer token) that lets local AI agents and apps like Minis Wiki enqueue, pause, resume, limit, and monitor downloads headlessly.

## Key Features

- Multi-threaded HTTP/HTTPS downloads with pause/resume, queue limits, speed throttling, auto-retry, and archive extraction
- Embedded MCP & Agent API on 127.0.0.1:8799 (configurable port, 256-bit Bearer token) for headless control by AI agents and companion Minis apps
- Privacy-respecting Android SAF folder selection (works without broad All-Files permission) plus automatic category filtering (APK, Video, Archives, Docs, etc.)
- Smart network & power controls: unmetered/Wi-Fi-only mode, battery-level guards, autostart, and optional built-in browser with ad blocker
- Unified 2-level Minis App Suite Settings hub with Light, Dark, and AMOLED themes and Material You monochrome icon
- 100% open source under GNU GPL-3.0-only with zero ads and zero analytics

## Screenshots

| Screen | Description |
|---|---|
| `screenshots/01-add-download.png` | Add download dialog with auto-detected file size, SAF folder picker and queue options |
| `screenshots/02-categories.png` | Category filters (Documents, Images, Video, APK, Audio, Archives), status and sorting |
| `screenshots/03-settings.png` | Unified Minis Settings hub with live MCP & Agent API status indicator |
| `screenshots/04-mcp-api.png` | Remote control for AI agents via local loopback HTTP JSON / MCP API with Bearer token |

## Download & Links

- **GitHub Repository:** https://github.com/agaruppa/minis-downloader
- **Latest Release (APK):** https://github.com/agaruppa/minis-downloader/releases/latest
- **Issue Tracker:** https://github.com/agaruppa/minis-downloader/issues
- **F-Droid Repository URL:** `https://agaruppa.github.io/fdroid/repo`
- **F-Droid Repo Page:** https://agaruppa.github.io/fdroid/
- **F-Droid Signing Key (SHA-256):** `5E:EE:D6:29:49:82:2A:EE:D2:70:74:DF:33:27:EC:41:A0:D9:03:10:59:EF:56:C8:E2:16:B6:88:A7:E1:0D:EF`
- **Obtainium:** add `https://github.com/agaruppa/minis-downloader` directly

## Technical Details

- **Package ID:** `com.tachibana.downloader`
- **Latest Version:** `2.2.3` (versionCode `22`)
- **Minimum Android:** Android 5.0+ (API 21)
- **License:** `GPL-3.0-only` (100% FOSS, no ads, no trackers)
- **Categories:** Internet, Tools
- **Tech Stack:** Java / Android SDK, multi-threaded HTTP/HTTPS engine, SAF, embedded HTTP JSON / MCP server
