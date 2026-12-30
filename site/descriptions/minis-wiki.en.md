# Minis Wiki

> **100% offline Kiwix ZIM knowledge search & reader with on-device ONNX translation**

![Minis Wiki icon](icon.png)

## Summary

Lightweight offline encyclopedia and documentation reader powered by libkiwix: search and read local .zim archives with images, translate articles offline using ONNX OPUS-MT (no LLM), browse the Kiwix catalog, and expose 13 MCP tools to AI agents.

## Overview

Minis Wiki turns any folder of Kiwix `.zim` archives—Wikipedia, DevDocs, Stack Overflow, ArchWiki, iFixit, Vikidia—into an instant, 100% offline personal knowledge base on Android, styled in the clean Minis App Suite aesthetic. Powered natively by `libkiwix`, it searches across multiple ZIM volumes simultaneously with zero internet connection and renders full articles with original images directly from the archive.

Need Russian translations offline? Minis Wiki optionally downloads compact ONNX Runtime + OPUS-MT neural translation models (`en-ru`, `de-ru`, `fr-ru`, `es-ru`, `uk-ru`) directly on-device with no cloud API or LLM required. It also includes a Kiwix OPDS catalog with one-tap download handoff to Minis Downloader, a 4×1 search widget for Minis Launcher, and an embedded local MCP server with 13 `wiki_*` tools for AI agents.

## Key Features

- Direct 100% offline search and reading across multiple local Kiwix `.zim` volumes via native `libkiwix` with real embedded image rendering and LRU cache
- Optional on-device offline Russian translation powered by ONNX Runtime + OPUS-MT (no LLM, no cloud, works completely air-gapped)
- Built-in Kiwix OPDS catalog browser with language/topic filters and direct download handoff to Minis Downloader or Android DownloadManager
- Embedded local Streamable HTTP MCP server (`127.0.0.1:8798`, Bearer auth) exposing 13 `wiki_*` tools for AI agents (search, read, translate, catalog, diagnostics)
- One-line 4×1 search widget tailored for the Minis Launcher carousel + automatic Minis Launcher theme sync (Light / Dark / AMOLED Slate)
- Local folder APK self-updater, 2-level Settings hub, and 100% open-source GPL-3.0-only codebase

## Screenshots

| Screen | Description |
|---|---|
| `screenshots/01-library.png` | Local ZIM library overview with instant volume filters and search bar |
| `screenshots/02-search.png` | Instant 100% offline full-text search across multiple ZIM archives |
| `screenshots/03-article.png` | Clean offline article reader with embedded images and one-tap neural translation |
| `screenshots/04-catalog.png` | Built-in Kiwix OPDS catalog with direct handoff to Minis Downloader |
| `screenshots/05-settings.png` | Unified Settings hub: reading appearance, ZIM library, ONNX translation and MCP server |

## Download & Links

- **GitHub Repository:** https://github.com/agaruppa/minis-wiki
- **Latest Release (APK):** https://github.com/agaruppa/minis-wiki/releases/latest
- **Issue Tracker:** https://github.com/agaruppa/minis-wiki/issues
- **F-Droid Repository URL:** `https://agaruppa.github.io/fdroid/repo`
- **F-Droid Repo Page:** https://agaruppa.github.io/fdroid/
- **F-Droid Signing Key (SHA-256):** `5E:EE:D6:29:49:82:2A:EE:D2:70:74:DF:33:27:EC:41:A0:D9:03:10:59:EF:56:C8:E2:16:B6:88:A7:E1:0D:EF`
- **Obtainium:** add `https://github.com/agaruppa/minis-wiki` directly

## Technical Details

- **Package ID:** `io.github.agaruppa.miniswiki`
- **Latest Version:** `0.2.2` (versionCode `5`)
- **Minimum Android:** Android 8.0+ (API 26)
- **License:** `GPL-3.0-only` (100% FOSS, no ads, no trackers)
- **Categories:** Reference, Education, Reading
- **Tech Stack:** Kotlin, Jetpack Compose, libkiwix / libzim, ONNX Runtime (OPUS-MT), Streamable HTTP MCP
