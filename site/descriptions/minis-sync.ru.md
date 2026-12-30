# Minis Sync

> **Open-source синхронизатор облачных папок на встроенном rclone с MCP-сервером**

![Иконка Minis Sync](icon.png)

## Краткое описание

Лёгкий синхронизатор папок на базе нативного встроенного rclone (v1.76.1): вход в Google Drive в 1 клик с поддержкой расшаренных папок, импорт rclone.conf (SFTP, WebDAV, S3), двусторонний bisync, расписание и MCP-сервер для ИИ.

## Подробнее

Minis Sync переносит мощь актуального `rclone` (v1.76.1, собран нативно как `librclone.so`) в лёгкий и понятный интерфейс Android в едином стиле Minis App Suite. Подключайте Google Drive в один клик через браузер — включая работу с расшаренными папками (`root_folder_id` / `shared_with_me`) — или импортируйте готовый `rclone.conf` для SFTP, WebDAV, Nextcloud, S3 и десятков других облачных хранилищ.

Поддерживаются двусторонняя синхронизация (`rclone bisync`), выгрузка/скачивание без удаления, зеркалирование, фоновое расписание, защита папок от галереи (`.nomedia`) и подробный журнал операций. Встроенный Streamable HTTP MCP-сервер (порт `8798`, Bearer-токен, localhost и Tailscale/LAN) даёт Minis AI и другим агентам прямой доступ к управлению задачами, запуску синка и работе с файлами в облаках.

## Ключевые возможности

- Встроенный свежий `rclone` (`librclone.so`, v1.76.1, arm64-v8a) — высокая скорость и полная совместимость с экосистемой rclone
- Вход в Google Drive в 1 клик с поддержкой расшаренных папок (`root_folder_id` / `shared_with_me`) и импорт готового `rclone.conf` (SFTP, WebDAV, S3 и др.)
- 5 режимов синхронизации: двусторонняя (`bisync`), выгрузка, зеркало в облако, скачивание и зеркало с облака + расписание и автозащита `.nomedia`
- Встроенный Streamable HTTP MCP-сервер (JSON-RPC 2.0, порт 8798, Bearer-токен) с 12 инструментами (`sync_status`, `sync_list_remotes`, `sync_run`, `sync_ls`, `sync_copy` и др.)
- Единый двухуровневый центр настроек Minis App Suite, синхронизация темы с Minis Launcher, вход по отпечатку пальца (не блокирует MCP) и самообновление APK
- 100% открытый код: приложение под лицензией GPL-3.0-only (встроенный rclone — MIT), без рекламы и слежки

## Скриншоты

| Файл | Описание |
|---|---|
| `screenshots/01-tasks.png` | Панель задач синхронизации: двусторонний rclone bisync, выгрузка/скачивание и зеркалирование |
| `screenshots/02-remotes.png` | Подключённые облака: вход в Google Drive в 1 клик и импорт rclone.conf (SFTP, WebDAV, S3) |
| `screenshots/03-mcp-server.png` | Встроенный Streamable HTTP MCP-сервер для ИИ-агентов с Bearer-токеном и доступом по Tailscale/LAN |
| `screenshots/04-settings.png` | Единый центр настроек Minis: оформление, расписание rclone, MCP-сервер, биометрия и обновления |

## Скачать и ссылки

- **Репозиторий GitHub:** https://github.com/agaruppa/minis-sync
- **Последний релиз (APK):** https://github.com/agaruppa/minis-sync/releases/latest
- **Баг-трекер / Issues:** https://github.com/agaruppa/minis-sync/issues
- **Адрес F-Droid репозитория:** `https://agaruppa.github.io/fdroid/repo`
- **Страница F-Droid репозитория:** https://agaruppa.github.io/fdroid/
- **Отпечаток ключа F-Droid (SHA-256):** `5E:EE:D6:29:49:82:2A:EE:D2:70:74:DF:33:27:EC:41:A0:D9:03:10:59:EF:56:C8:E2:16:B6:88:A7:E1:0D:EF`
- **Obtainium:** добавить `https://github.com/agaruppa/minis-sync` напрямую

## Технические характеристики

- **Пакет (Package ID):** `io.github.agaruppa.minissync`
- **Актуальная версия:** `0.1.1` (versionCode `2`)
- **Минимальный Android:** Android 8.0+ (API 26)
- **Лицензия:** `GPL-3.0-only` (100% open-source, без рекламы и трекеров)
- **Категории:** System, Internet, Productivity
- **Технологии:** Kotlin, Jetpack Compose, embedded rclone (v1.76.1 librclone.so), Streamable HTTP MCP
