# site/ — source of the Minis App Suite showcase

Everything in the published pages is generated from the files in this directory.

Published structure (GitHub Pages, branch `gh-pages`):

| path | role |
|---|---|
| `index.html` | showcase landing page: hero, 8 app tiles, “How to install” |
| `<slug>/index.html` | one page per app: gallery, description, links, other apps |
| `style.css` | shared stylesheet (dark theme by default, light on toggle) |
| `fonts/` | self-hosted Inter (woff2, OFL — see `fonts/Inter-LICENSE.txt`) |
| `assets/{icons,thumbs,screens}` | icons, 360px thumbs, 720px screenshots |
| `repo/`, `obtainium.json`, `README.md`, `test/` | F-Droid repo and other non-generated files |

| file | role |
|---|---|
| `index.json` | catalogue data: suite header, the 8 apps, their links, versions (reference only), categories, `mcp` flag, screenshot list with captions (EN/RU) |
| `descriptions/<slug>.en.md`, `<slug>.ru.md` | full app descriptions (Markdown) |
| `build.py` | generates `../index.html` and `../<slug>/index.html` from `index.json` + `descriptions/` (stdlib only) |
| `make_assets.py` | builds `../assets/{icons,thumbs,screens}` from a content pack (needs Pillow) |
| `icons/<slug>.png` | icon overrides: used instead of the pack icon when present |

## Rebuild the page

```sh
cd ~/fdroid-pages
python3 site/build.py            # writes ./index.html and ./<slug>/index.html
python3 site/build.py --check    # exit 0 if every generated page is already up to date
```

The script is deterministic: running it twice gives byte-identical pages. The hero
screenshot is the first screenshot of the app named in `suite.featured` (falling back to
the first app by `order`); add that key to `site/index.json` to change it.

## Updating versions / adding an app

Versions come from the repository index, not from `site/index.json`: `build.py`
(`load_repo_versions()`) reads `../repo/index-v1.json` and takes the highest
`versionCode` per `packageId`, then rewrites `version` / `versionCode` for every app.
If the index file or a package is missing, the build fails with exit 2.

The `version` / `versionCode` fields in `site/index.json` are kept for reference only:
when they drift away from the repo index, `build.py` prints a `WARNING` on stderr and
`python3 site/build.py --check` exits 1 (the pages are still generated from the index).

1. Add an app entry to `site/index.json` (slug, name, packageId, links, tagline,
   screenshots). No version bump needed — bump the repo (`fdroid update` + `publish.sh`)
   and rebuild.
   `"mcp": true` adds the **MCP** chip to the card and to the app page (with a legend
   line) — for apps that ship a built-in local MCP server: currently `minis-downloader`,
   `minis-wiki`, `minis-crm`, `minis-sync`. `false` or no key — no chip.
2. Optional: add `descriptions/<slug>.en.md` and `.ru.md`.
3. Optional: `python3 site/make_assets.py <content-pack-dir>` to refresh icons and screenshots.
4. `python3 site/build.py`, then `python3 site/build.py --check` (must exit 0), and commit.

`publish.sh` still runs `update_site_versions.py`, which rewrites the text of
`<span class="ver-num" data-pkg="…">` — the same markup this generator emits, so
versions stay in sync after a repo publish.

## What the generator does with the Markdown

* `## Summary` / `## Краткое описание` becomes the lede paragraph of the app page.
* `## Overview`, `## Key Features`, `## Technical Details` (and the RU twins) become the
  description sections of the app page.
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
