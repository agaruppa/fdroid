# Minis Sync

> **Open-source rclone cloud folder sync for Android with embedded MCP server**

![Minis Sync icon](icon.png)

## Summary

Lightweight cloud folder synchronizer powered by native embedded rclone (v1.76.1): one-click Google Drive OAuth with shared folders, SFTP/WebDAV/S3 via rclone.conf, bidirectional bisync, scheduler, and an embedded MCP server for AI agents.

## Overview

Minis Sync brings the full power of upstream `rclone` (v1.76.1 compiled natively as `librclone.so`) into a clean, modern Android interface built in the unified Minis App Suite style. Connect Google Drive in one tap via browser OAuth—including support for shared folders (`root_folder_id` / `shared_with_me`)—or import any existing `rclone.conf` for SFTP, WebDAV, Nextcloud, S3, Dropbox, and dozens of other backends.

Create bidirectional (`rclone bisync`), upload copy, download copy, or mirror tasks with scheduled background runs, `.nomedia` gallery protection, and detailed run logs. An embedded Streamable HTTP MCP server (`port 8798`, Bearer auth, localhost + Tailscale/LAN) lets Minis AI and other agents list remotes, manage sync tasks, trigger runs, and copy cloud files directly.

## Key Features

- Native embedded `rclone` (`librclone.so`, v1.76.1, arm64-v8a) — fast, reliable, and compatible with standard rclone remotes
- One-click Google Drive OAuth login with shared folder support (`root_folder_id` / `shared_with_me`) + direct `rclone.conf` import for SFTP, WebDAV, S3, etc.
- Flexible sync modes: bidirectional (`rclone bisync`), upload copy, cloud mirror, download copy, and local mirror with background scheduling and `.nomedia` protection
- Embedded Streamable HTTP MCP server (JSON-RPC 2.0, port 8798, Bearer auth) with 12 tools (`sync_status`, `sync_list_remotes`, `sync_run`, `sync_ls`, `sync_copy`, etc.)
- Unified 2-level Minis App Suite Settings hub, Minis Launcher theme sync, biometric lock (without interrupting MCP), and local folder APK self-updater
- 100% open source: app licensed under GPL-3.0-only (embedded rclone under MIT), zero ads and zero telemetry

## Screenshots

| Screen | Description |
|---|---|
| `screenshots/01-tasks.png` | Sync tasks dashboard supporting bidirectional rclone bisync, upload/download copy and mirror modes |
| `screenshots/02-remotes.png` | Connected clouds: one-click Google Drive OAuth plus imported rclone.conf (SFTP, WebDAV, S3) |
| `screenshots/03-mcp-server.png` | Embedded Streamable HTTP MCP server for AI agents with Bearer token and Tailscale/LAN mode |
| `screenshots/04-settings.png` | Unified Minis Settings hub: appearance, rclone scheduler, MCP server, biometrics and updates |

## Download & Links

- **GitHub Repository:** https://github.com/agaruppa/minis-sync
- **Latest Release (APK):** https://github.com/agaruppa/minis-sync/releases/latest
- **Issue Tracker:** https://github.com/agaruppa/minis-sync/issues
- **F-Droid Repository URL:** `https://agaruppa.github.io/fdroid/repo`
- **F-Droid Repo Page:** https://agaruppa.github.io/fdroid/
- **F-Droid Signing Key (SHA-256):** `5E:EE:D6:29:49:82:2A:EE:D2:70:74:DF:33:27:EC:41:A0:D9:03:10:59:EF:56:C8:E2:16:B6:88:A7:E1:0D:EF`
- **Obtainium:** add `https://github.com/agaruppa/minis-sync` directly

## Technical Details

- **Package ID:** `io.github.agaruppa.minissync`
- **Latest Version:** `0.1.1` (versionCode `2`)
- **Minimum Android:** Android 8.0+ (API 26)
- **License:** `GPL-3.0-only` (100% FOSS, no ads, no trackers)
- **Categories:** System, Internet, Productivity
- **Tech Stack:** Kotlin, Jetpack Compose, embedded rclone (v1.76.1 librclone.so), Streamable HTTP MCP
