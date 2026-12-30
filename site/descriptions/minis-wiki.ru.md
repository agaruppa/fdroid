# Minis Wiki

> **100% оффлайн-поисковик и ридер баз Kiwix ZIM с локальным переводом на ONNX**

![Иконка Minis Wiki](icon.png)

## Краткое описание

Лёгкий автономный поисковик и читалка локальных архивов `.zim` на базе libkiwix: мгновенный поиск по всей библиотеке, статьи с картинками, оффлайн-перевод на русский через ONNX OPUS-MT (без LLM), каталог Kiwix и MCP-сервер на 13 инструментов.

## Подробнее

Minis Wiki превращает любую папку с архивами Kiwix `.zim` — Википедией, DevDocs, Stack Overflow, ArchWiki, iFixit или Vikidia — в быструю, полностью автономную базу знаний на Android в фирменном стиле Minis App Suite. Нативный движок `libkiwix` ищет сразу по всем подключённым томам без интернета и показывает статьи вместе с оригинальными изображениями прямо из архива.

Для чтения иноязычных статей в оффлайне встроена опциональная нейросетевая модель перевода на базе ONNX Runtime + OPUS-MT (`en-ru`, `de-ru`, `fr-ru`, `es-ru`, `uk-ru`) — без LLM и облачных серверов. Также есть встроенный каталог Kiwix OPDS с передачей загрузок в Minis Downloader, компактный виджет поиска 4×1 для Minis Launcher и локальный MCP-сервер с 13 инструментами `wiki_*` для ИИ-агентов.

## Ключевые возможности

- Прямой 100% оффлайн-поиск и чтение локальных архивов `.zim` через нативный `libkiwix` с отображением настоящих картинок из архива и LRU-кешем
- Опциональный оффлайн-перевод на русский язык без LLM (ONNX Runtime + OPUS-MT): модель скачивается один раз и далее работает полностью без сети
- Встроенный каталог Kiwix OPDS с фильтрами по языкам и темам и прямой отправкой закачек в Minis Downloader или системный загрузчик
- Встроенный локальный MCP-сервер (Streamable HTTP `127.0.0.1:8798`, Bearer-токен) с 13 инструментами `wiki_*` для ИИ-агентов
- Однострочный виджет поиска 4×1 для карусели Minis Launcher и автоматическая синхронизация темы оформления (Light / Dark / AMOLED Slate)
- Самообновление APK из локальной папки, двухуровневый центр настроек и полностью открытый код под лицензией GPL-3.0-only

## Скриншоты

| Файл | Описание |
|---|---|
| `screenshots/01-library.png` | Обзор локальной библиотеки ZIM с быстрыми фильтрами по томам и строкой поиска |
| `screenshots/02-search.png` | Мгновенный 100% оффлайн полнотекстовый поиск сразу по нескольким ZIM-архивам |
| `screenshots/03-article.png` | Чистая оффлайн-читалка статей с изображениями из ZIM и переводом без интернета |
| `screenshots/04-catalog.png` | Встроенный каталог Kiwix OPDS с прямой передачей загрузки в Minis Downloader |
| `screenshots/05-settings.png` | Единый центр настроек: чтение, библиотека ZIM, оффлайн-перевод ONNX и MCP-сервер |

## Скачать и ссылки

- **Репозиторий GitHub:** https://github.com/agaruppa/minis-wiki
- **Последний релиз (APK):** https://github.com/agaruppa/minis-wiki/releases/latest
- **Баг-трекер / Issues:** https://github.com/agaruppa/minis-wiki/issues
- **Адрес F-Droid репозитория:** `https://agaruppa.github.io/fdroid/repo`
- **Страница F-Droid репозитория:** https://agaruppa.github.io/fdroid/
- **Отпечаток ключа F-Droid (SHA-256):** `5E:EE:D6:29:49:82:2A:EE:D2:70:74:DF:33:27:EC:41:A0:D9:03:10:59:EF:56:C8:E2:16:B6:88:A7:E1:0D:EF`
- **Obtainium:** добавить `https://github.com/agaruppa/minis-wiki` напрямую

## Технические характеристики

- **Пакет (Package ID):** `io.github.agaruppa.miniswiki`
- **Актуальная версия:** `0.2.2` (versionCode `5`)
- **Минимальный Android:** Android 8.0+ (API 26)
- **Лицензия:** `GPL-3.0-only` (100% open-source, без рекламы и трекеров)
- **Категории:** Reference, Education, Reading
- **Технологии:** Kotlin, Jetpack Compose, libkiwix / libzim, ONNX Runtime (OPUS-MT), Streamable HTTP MCP
