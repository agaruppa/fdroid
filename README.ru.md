[English](README.md) | Русский

# F-Droid-репозиторий agaruppa

Собственный **F-Droid-репозиторий для всех приложений agaruppa**. Раздаётся через GitHub Pages из
ветки `gh-pages`; опубликованные файлы лежат в `repo/`.

Страница репозитория: <https://agaruppa.github.io/fdroid/>

## Как добавить репозиторий в F-Droid

1. Откройте **F-Droid → Настройки → Репозитории → +**.
2. Вставьте адрес репозитория (ниже) и нажмите **Добавить**.
3. Подтвердите отпечаток, который покажет клиент.

## Адрес репозитория

```
https://agaruppa.github.io/fdroid/repo
```

Подтвердите отпечаток, который показывает клиент:

```
Repo signing key (SHA-256):
5EEED62949822AEED27074DF3327EC41A0D9031059EF56C8E216B688A7E10DEF
```

Это ключ, которым подписан `index-v1.jar` (индекс). Он отличается от ключа *подписи приложений*,
который показывается при установке (для My News:
`5175dc6b921a50712e70872c71f4fc6c085ec44437aebd15fbd4cdfabdb26fc8`).

## Приложения в этом репозитории

Версии взяты из [`repo/index-v1.json`](https://agaruppa.github.io/fdroid/repo/index-v1.json) —
живого индекса, который отдаёт репозиторий.

| Пакет | Приложение | Актуальная версия | Исходники |
|---|---|---|---|
| `io.github.agaruppa.minislauncher` | **Minis Launcher** — минималистичный быстрый лаунчер для Android (GPL-3.0) | 1.0.36 (37) | [agaruppa/minis-launcher](https://github.com/agaruppa/minis-launcher) |
| `com.agaruppa.mynews` | **My News** — RSS-читалка в журнальном стиле (GPL-3.0) | 0.5.58 (66) | [agaruppa/mynews](https://github.com/agaruppa/mynews) |
| `com.minis.sysline` | **SysLine** — виджет на главный экран с живыми системными числами (GPL-3.0) | 4.8 (12) | [agaruppa/sysline](https://github.com/agaruppa/sysline) |
| `com.minis.weather` | **Minis Weather** — открытая погода: интерактивные графики на 10 дней, радар, предупреждения ECCC (GPL-3.0) | 1.0.30 (31) | [agaruppa/minis-weather](https://github.com/agaruppa/minis-weather) |
| `io.github.agaruppa.minisnews` | **Minis News** — журнальный RSS/Atom-ридер с переводом и полноэкранным режимом (GPL-3.0) | 0.1.12 (13) | [agaruppa/minisnews](https://github.com/agaruppa/minisnews) |
| `com.tachibana.downloader` | **Minis Downloader (DM)** — свободный менеджер загрузок с удалённым управлением ИИ-агентами через MCP (GPL-3.0) | 2.2.3 (22) | [agaruppa/minis-downloader](https://github.com/agaruppa/minis-downloader) |
| `io.github.agaruppa.miniswiki` | **Minis Wiki** — офлайн-поиск и чтение ZIM-библиотеки Kiwix с ONNX-переводом (GPL-3.0) | 0.2.2 (5) | [agaruppa/minis-wiki](https://github.com/agaruppa/minis-wiki) |
| `io.github.agaruppa.miniscrm` | **Minis CRM** — офлайн SQLite-CRM с MCP-сервером и доской диспетчеризации Google Sheets (GPL-3.0) | 0.1.6 (7) | [agaruppa/minis-crm](https://github.com/agaruppa/minis-crm) |
| `io.github.agaruppa.minissync` | **Minis Sync** — синхронизация rclone (Google Drive, SFTP, WebDAV) с MCP-сервером для ИИ Minis (GPL-3.0) | 0.1.1 (2) | [agaruppa/minis-sync](https://github.com/agaruppa/minis-sync) |
| `io.github.agaruppa.minisphoto` | **Minis Photo** — галерея и редактор фото в стиле Minis, полностью офлайн (Apache-2.0) | 1.0.0 (1) | [agaruppa/minis-photo](https://github.com/agaruppa/minis-photo) |

Страницы приложений в этом репозитории: <https://agaruppa.github.io/fdroid/repo/> — клиент видит
тот же индекс и предлагает к установке самый новый `versionCode`.

## Структура

| Путь | Что это |
|---|---|
| `repo/index-v1.jar` | подписанный индекс, который читает клиент F-Droid (v1) |
| `repo/index-v1.json` | текстовая копия того же индекса |
| `repo/index-v2.json`, `repo/index.jar`, `repo/entry.jar`, `repo/entry.json`, `repo/diff/` | новые форматы индекса и дельты |
| `repo/index.xml` | устаревший индекс (очень старые клиенты) |
| `repo/*.apk` | сами APK |
| `repo/icon.png`, `repo/icons*` | иконка репозитория и кэши иконок приложений |
| `repo/index.html` | человекочитаемая страница, сгенерированная fdroidserver |
| `index.html` | небольшая посадочная страница этого сайта |

**Ключ подписи репозитория** (`repo-keystore.p12`), `config.yml` для fdroidserver и метаданные
приложений **не** лежат в этом репозитории. Они живут вне git, в рабочем каталоге
`/var/minis/shared/mynews/fdroid` (резервная копия ключа — там же; потеря ключа заставит всех
пользователей удалить и заново добавить репозиторий).

## Как добавить новую версию существующего приложения

Рабочий каталог: `/var/minis/shared/mynews/fdroid` (там `config.yml`, `repo-keystore.p12`,
`metadata/`, `repo/`).

```sh
cd /var/minis/shared/mynews/fdroid
export PATH=/usr/lib/jvm/java-17-openjdk/bin:/opt/android-sdk/build-tools/36.0.0:$PATH
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk

# 1. новый APK в репозиторий
cp /path/to/mynews-0.5.47.apk repo/

# 2. поднять metadata/com.agaruppa.mynews.yml:
#      Builds: добавить  - versionName: 0.5.47 / versionCode: 55 / commit: <sha>
#      CurrentVersion: 0.5.47 ; CurrentVersionCode: 55

# 3. пересобрать и заново подписать индекс
fdroid update

# 4. опубликовать на GitHub Pages (ветка gh-pages)
sh /var/minis/shared/mynews/fdroid/publish.sh
```

`publish.sh` копирует `repo/` в рабочую копию сайта, коммитит и пушит в `gh-pages`.

Заметки:

- `fdroid update` нужен **JDK 17** (JDK 21 падает в песочнице Android) и `apksigner` из
  build-tools 36 в `PATH`; без apksigner подпись APK v2/v3 читается неверно и APK уезжает в
  `archive/`.
- `archive_older: 0` в `config.yml` оставляет старые APK в репозитории; клиент ставит самый
  высокий `versionCode`.
- `AutoUpdateMode: Version` + `UpdateCheckMode: Tags ^v[0-9]+\.[0-9]+\.[0-9]+$` заставляют
  `fdroid update` самому подхватывать свежий тег релиза; запись `Builds:` фиксирует коммит, из
  которого собран APK.
- `Binaries: https://github.com/agaruppa/mynews/releases/download/v%v/mynews-%v.apk` документирует,
  откуда взят готовый APK (GitHub-релиз той же версии).

## Как добавить новое приложение (одна команда, когда есть файл метаданных)

1. Положите файл метаданных нового пакета в `metadata/`
   (например, `metadata/io.github.agaruppa.minislauncher.yml`):

   ```yaml
   Categories:
     - Launcher
   License: GPL-3.0-only
   AuthorName: agaruppa
   AuthorEmail: agaruppa@users.noreply.github.com
   SourceCode: https://github.com/agaruppa/minis-launcher
   IssueTracker: https://github.com/agaruppa/minis-launcher/issues
   AutoName: Minis Launcher
   Summary: <одна строка, <= 80 символов>
   Description: |-
     <абзацы>
   RepoType: git
   Repo: https://github.com/agaruppa/minis-launcher.git
   Binaries: https://github.com/agaruppa/minis-launcher/releases/download/v%v/minis-launcher-%v.apk
   Builds:
     - versionName: 1.0.0
       versionCode: 1
       commit: <полный sha>
   AutoUpdateMode: Version
   UpdateCheckMode: Tags ^v[0-9]+\.[0-9]+\.[0-9]+$
   CurrentVersion: 1.0.0
   CurrentVersionCode: 1
   ```

2. Положите его APK в `repo/` и выполните:

   ```sh
   cd /var/minis/shared/mynews/fdroid
   export PATH=/usr/lib/jvm/java-17-openjdk/bin:/opt/android-sdk/build-tools/36.0.0:$PATH
   export JAVA_HOME=/usr/lib/jvm/java-17-openjdk
   cp /path/to/minis-launcher-1.0.0.apk repo/
   fdroid update && sh publish.sh
   ```

   Один запуск `fdroid update` сканирует `repo/`, сопоставляет каждый APK с его метаданными по
   `versionCode`, добавляет новый пакет в тот же подписанный индекс и перегенерирует кэши иконок.
   Менять конфиг не нужно — репозиторий это один индекс для всех пакетов.
3. При желании добавьте строку в таблицу «Приложения в этом репозитории» выше.

## Отключение и удаление

Чтобы убрать приложение из индекса, не удаляя APK, добавьте `Disabled: <причина>` в его
метаданные и выполните `fdroid update && sh publish.sh`.
