# site/ — source of the Minis App Suite catalogue page

Everything in the published page is generated from the files in this directory.

| file | role |
|---|---|
| `index.json` | catalogue data: suite header, the 8 apps, their links, versions, categories, screenshot list with captions (EN/RU) |
| `descriptions/<slug>.en.md`, `<slug>.ru.md` | full app descriptions (Markdown) |
| `build.py` | generates `../index.html` from `index.json` + `descriptions/` (stdlib only) |
| `make_assets.py` | builds `../assets/{icons,thumbs,screens}` from a content pack (needs Pillow) |
| `icons/<slug>.png` | icon overrides: used instead of the pack icon when present |

## Rebuild the page

```sh
cd ~/fdroid-pages
python3 site/build.py            # writes ./index.html
python3 site/build.py --check    # exit 0 if index.html is already up to date
```

The script is deterministic: running it twice gives a byte-identical `index.html`.

## Updating versions / adding an app

1. Edit `site/index.json` (bump `version` / `versionCode`, add an app entry).
2. Optional: add `descriptions/<slug>.en.md` and `.ru.md`.
3. Optional: `python3 site/make_assets.py <content-pack-dir>` to refresh icons and screenshots.
4. `python3 site/build.py` and commit.

`publish.sh` still runs `update_site_versions.py`, which rewrites the text of
`<span class="ver-num" data-pkg="…">` — the same markup this generator emits, so
versions stay in sync after a repo publish.

## What the generator does with the Markdown

* `## Summary` / `## Краткое описание` becomes the visible lede of the card.
* `## Overview`, `## Key Features`, `## Technical Details` (and the RU twins) go into
  the collapsible “Full description” block.
* `## Screenshots` and `## Download & Links` are dropped: the card shows the gallery with
  captions and the link buttons instead. That also keeps screenshots that are deliberately
  **not** published (see below) out of the page text.

## Deliberately unpublished screenshots

Removed from `index.json` because they show personal data (client addresses, access codes,
a person's name, token fragments):

* `minis-crm/screenshots/01-objects.png`
* `minis-crm/screenshots/02-object-detail.png`
* `minis-crm/screenshots/03-reports.png`
* `minis-launcher/screenshots/03-timeline.png`
* `minis-downloader/screenshots/04-mcp-api.png`
* `minis-sync/screenshots/03-mcp-server.png`

`make_assets.py` converts only the screenshots listed in `index.json`, so removing an entry
there also removes the files from `assets/thumbs` and `assets/screens`.

## Icons

`icons/` holds the icons actually published. Six of them are the pack icons; two are rendered
from the apps' adaptive-icon vector drawables (`ic_launcher_background.xml` +
`ic_launcher_foreground.xml` → SVG → PNG 512×512):

* `minis-wiki.png` — the pack icon was the *Minis News* newspaper; the repo vector (green book
  with a magnifier) is the real icon.
* `minis-sync.png` — the repo vector, identical to the one in `minis-crm` (the minis-sync
  repository carries the CRM artwork), so the two apps currently show the same icon.
