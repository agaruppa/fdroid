# Minis CRM

> **Offline-first field & property CRM with FTS4 search, dispatch board & built-in MCP server**

![Minis CRM icon](icon.png)

## Summary

Fast local SQLite CRM for field service and commercial property management: clients, buildings, roof access codes, visit reports, work plans, tenants, Google Sheets dispatch board, Drive sync, and a full read/write MCP server for AI agents.

## Overview

Minis CRM is a lightweight, offline-first Android CRM built for real-world field service and building management. Keep your entire portfolio of clients, commercial properties, access codes, roof systems, visit reports, work plans, tenants, contractors, and roof map photos right in a local SQLite database with instant FTS4 full-text search—no monthly SaaS fees and no cloud lock-in.

For team and AI workflows, Minis CRM integrates with a Google Sheets Online Dispatch Board (with scheduled morning alerts), supports bidirectional Google Drive folder sync via an open Apps Script bridge, protects sensitive records with fingerprint unlock and `.nomedia` privacy, and runs an embedded Streamable HTTP MCP server (localhost or Tailscale/LAN) so AI agents can query and update CRM records securely.

## Key Features

- Local SQLite + FTS4 instant full-text search across clients, buildings, addresses, access codes, visit reports, work plans, tenants, and contractors
- Rich building cards with one-tap access code copy, roof system specs, contact directory, attachments/roof maps, and linked reports & work plans
- Embedded Streamable HTTP MCP server (JSON-RPC 2.0, Bearer token, localhost + Tailscale/LAN) with full read/write, backup, and dispatch board tools for AI agents
- Google Sheets Online Dispatch Board integration parsing daily crews, work orders, and sites with scheduled morning notifications
- End-to-end Google Drive folder sync (LWW merge of DB + attachments), full JSON/SQLite backup & import, and `.nomedia` gallery protection
- Biometric lock (without blocking background MCP), 4×1 quick-search widget, Minis Launcher theme sync, and local folder APK self-updater

## Screenshots

| Screen | Description |
|---|---|
| `screenshots/01-objects.png` | Commercial buildings & properties list with access codes, roof systems and instant FTS4 search |
| `screenshots/02-object-detail.png` | Building card: client link, one-tap access code copy, roof notes, visit reports and work plans |
| `screenshots/03-reports.png` | Visit reports timeline with work order numbers, tenants, units and inspection notes |
| `screenshots/04-settings.png` | Two-level Settings hub: Drive sync, biometrics, Online Board, MCP server and backup/import |

## Download & Links

- **GitHub Repository:** https://github.com/agaruppa/minis-crm
- **Latest Release (APK):** https://github.com/agaruppa/minis-crm/releases/latest
- **Issue Tracker:** https://github.com/agaruppa/minis-crm/issues
- **F-Droid Repository URL:** `https://agaruppa.github.io/fdroid/repo`
- **F-Droid Repo Page:** https://agaruppa.github.io/fdroid/
- **F-Droid Signing Key (SHA-256):** `5E:EE:D6:29:49:82:2A:EE:D2:70:74:DF:33:27:EC:41:A0:D9:03:10:59:EF:56:C8:E2:16:B6:88:A7:E1:0D:EF`
- **Obtainium:** add `https://github.com/agaruppa/minis-crm` directly

## Technical Details

- **Package ID:** `io.github.agaruppa.miniscrm`
- **Latest Version:** `0.1.6` (versionCode `7`)
- **Minimum Android:** Android 8.0+ (API 26)
- **License:** `GPL-3.0-only` (100% FOSS, no ads, no trackers)
- **Categories:** Productivity, Business
- **Tech Stack:** Kotlin, Jetpack Compose, SQLite + FTS4, Streamable HTTP MCP, Google Sheets / Drive Bridge
