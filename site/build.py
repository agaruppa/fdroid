#!/usr/bin/env python3
"""Generate the bilingual Minis App Suite showcase from site/index.json and
site/descriptions/<slug>.{en,ru}.md.

Outputs (all deterministic, stdlib only):
    <site-root>/index.html            — showcase landing page (hero + app tiles + install)
    <site-root>/<slug>/index.html     — one page per app (gallery, description, links)

Versions (version/versionCode) are NOT taken from index.json: the single source of
truth is the published F-Droid index at <site-root>/repo/index-v1.json (newest build
per packageId).  index.json keeps the fields for reference only; --check warns when
they drift away from the repository index.

Usage:
    python3 site/build.py            # writes index.html and <slug>/index.html for every app
    python3 site/build.py --check    # exit 1 if any generated page would change, or if
                                     # site/index.json versions differ from repo/index-v1.json

Layout expected:
    <site-root>/site/index.json
    <site-root>/site/descriptions/<slug>.en.md, <slug>.ru.md
    <site-root>/repo/index-v1.json      (source of truth for versions; required)
    <site-root>/style.css               (hand-written, not generated)
    <site-root>/assets/{icons,thumbs,screens}/...
    <site-root>/fonts/InterVariable.woff2
"""
import html
import json
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
OUT = os.path.join(ROOT, 'index.html')
REPO_INDEX = os.path.join(ROOT, 'repo', 'index-v1.json')

MCP_TIP_EN = 'Local MCP server'
MCP_TIP_RU = 'Локальный MCP-сервер'
# Same explanation for screen readers and touch devices (no hover): aria-label.
MCP_ARIA_EN = 'MCP — built-in local MCP server'
MCP_ARIA_RU = 'MCP — встроенный локальный MCP-сервер'

# Sections of description.*.md that the site drops: the gallery and the link block are
# rendered from index.json instead (and the gallery only lists approved screenshots).
DROP_SECTIONS = {
    'screenshots', 'скриншоты',
    'download & links', 'скачать и ссылки',
}
LEDE_SECTIONS = {'summary', 'краткое описание'}

LICENSE_URL = 'https://www.gnu.org/licenses/gpl-3.0.html'
LICENSE_URLS = {
    'Apache-2.0': 'https://www.apache.org/licenses/LICENSE-2.0',
    'MIT': 'https://opensource.org/licenses/MIT',
}

def license_url(license_id):
    """Canonical license text URL for the license named in the catalogue."""
    return LICENSE_URLS.get(str(license_id), LICENSE_URL)


# --------------------------------------------------------------------------- helpers
def esc(text):
    """Escape for HTML text nodes."""
    return html.escape(str(text), quote=False)


def attr(text):
    """Escape for a double-quoted HTML attribute value."""
    return (html.escape(str(text), quote=True)
            .replace('\n', '&#10;').replace('\r', ''))


def bi(en, ru, tag='span', cls=None, extra=''):
    """Bilingual element: markup carried in data-en/data-ru, English as default content."""
    a = 'data-en="%s" data-ru="%s"' % (attr(en), attr(ru))
    if cls:
        a += ' class="%s"' % cls
    if extra:
        a += ' ' + extra
    return '<%s %s>%s</%s>' % (tag, a, en, tag)


def png_size(path):
    """Width/height of a PNG file from its IHDR chunk (no Pillow needed)."""
    with open(path, 'rb') as fh:
        head = fh.read(24)
    if head[:8] != b'\x89PNG\r\n\x1a\n':
        return None
    w, h = struct.unpack('>II', head[16:24])
    return w, h


def die(message):
    """Abort the build with a readable error instead of writing half a site."""
    sys.stderr.write('build.py: error: %s\n' % message)
    raise SystemExit(2)


def load_repo_versions():
    """{packageId: (versionName, versionCode)} from repo/index-v1.json (newest build).

    The F-Droid repository index is the single source of truth for versions; the
    showcase must never publish a version that is not in the repository.
    """
    rel = os.path.relpath(REPO_INDEX, ROOT)
    if not os.path.isfile(REPO_INDEX):
        die('repository index not found: %s (expected the published F-Droid index at '
            '%s; run publish.sh or check out the gh-pages branch first)' % (REPO_INDEX, rel))
    try:
        with open(REPO_INDEX, encoding='utf-8') as fh:
            index = json.load(fh)
    except Exception as exc:  # noqa: BLE001
        die('cannot parse %s: %s' % (rel, exc))
    packages = index.get('packages') if isinstance(index, dict) else None
    if not isinstance(packages, dict) or not packages:
        die('%s has no "packages" map' % rel)
    versions = {}
    for package_id, builds in packages.items():
        if not isinstance(builds, list) or not builds:
            continue
        best = max(builds, key=lambda b: b.get('versionCode') or 0)
        versions[package_id] = (str(best.get('versionName', '?')),
                                best.get('versionCode', '?'))
    return versions


def mcp_badge(cls):
    """Small 'MCP' chip marking an app that ships a built-in local MCP server.

    The explanation is available both on hover (title) and without hover:
    role="img" + aria-label, translated by the same data-* mechanism as the title.
    """
    return ('<span class="%s" role="img" aria-label="%s" data-aria-en="%s"'
            ' data-aria-ru="%s" title="%s" data-title-en="%s" data-title-ru="%s"'
            ' data-en="MCP" data-ru="MCP">MCP</span>'
            % (cls, attr(MCP_ARIA_EN), attr(MCP_ARIA_EN), attr(MCP_ARIA_RU),
               attr(MCP_TIP_EN), attr(MCP_TIP_EN), attr(MCP_TIP_RU)))


# ----------------------------------------------------------------------- markdown
URL_RE = re.compile(r'https?://[^\s<>"\']+')


def _autolink(text):
    def repl(m):
        url = m.group(0)
        tail = ''
        while url and url[-1] in '.,;:':
            tail = url[-1] + tail
            url = url[:-1]
        while url.endswith(')') and url.count('(') < url.count(')'):
            tail = ')' + tail
            url = url[:-1]
        return '<a href="%s">%s</a>%s' % (attr(url), esc(url), tail)
    return URL_RE.sub(repl, text)


def inline(text):
    """Inline markdown: `code`, **bold**, bare URLs."""
    chunks = re.split(r'(`[^`]+`)', text)
    out = []
    for chunk in chunks:
        if len(chunk) > 1 and chunk.startswith('`') and chunk.endswith('`'):
            out.append('<code>%s</code>' % esc(chunk[1:-1]))
            continue
        s = esc(chunk)
        s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
        out.append(_autolink(s))
    return ''.join(out)


def render_blocks(lines):
    """Render a list of markdown lines (a section body) to HTML."""
    out = []
    para = []
    items = []
    table = []

    def flush_para():
        if para:
            out.append('<p>%s</p>' % inline(' '.join(para)))
            del para[:]

    def flush_list():
        if items:
            out.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % inline(i) for i in items))
            del items[:]

    def flush_table():
        if not table:
            return
        rows = [r for r in table if not re.match(r'^\|[\s:|-]+\|?$', r)]
        cells = [[c.strip() for c in r.strip().strip('|').split('|')] for r in rows]
        if len(cells) > 1:
            head, body = cells[0], cells[1:]
            parts = ['<table><thead><tr>']
            parts += ['<th>%s</th>' % inline(c) for c in head]
            parts.append('</tr></thead><tbody>')
            for row in body:
                parts.append('<tr>%s</tr>' % ''.join('<td>%s</td>' % inline(c) for c in row))
            parts.append('</tbody></table>')
            out.append(''.join(parts))
        del table[:]

    for raw in lines:
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped:
            flush_para(); flush_list(); flush_table()
            continue
        if stripped.startswith('!['):
            continue  # inline images (the icon) are rendered by the page itself
        if stripped.startswith('|'):
            flush_para(); flush_list()
            table.append(stripped)
            continue
        flush_table()
        if stripped.startswith('- '):
            flush_para()
            items.append(stripped[2:].strip())
            continue
        if stripped.startswith('> '):
            flush_para(); flush_list()
            out.append('<blockquote><p>%s</p></blockquote>' % inline(stripped[2:].strip()))
            continue
        flush_list()
        para.append(stripped)
    flush_para(); flush_list(); flush_table()
    return '\n'.join(out)


def render_md(text):
    """Split a description markdown into (title, lede_html, body_html)."""
    sections = []
    title = None
    current = None
    for line in text.splitlines():
        if line.startswith('# ') and title is None and current is None:
            title = line[2:].strip()
            continue
        if line.startswith('## '):
            current = [line[3:].strip(), []]
            sections.append(current)
            continue
        if current is not None:
            current[1].append(line)

    lede, body = [], []
    for heading, lines in sections:
        key = heading.strip().lower()
        if key in DROP_SECTIONS:
            continue
        block = render_blocks(lines)
        if not block:
            continue
        if key in LEDE_SECTIONS:
            lede.append(block)
        else:
            body.append('<h4>%s</h4>\n%s' % (esc(heading), block))
    return title, '\n'.join(lede), '\n'.join(body)


def lang_block(lang, inner, cls):
    hidden = '' if lang == 'en' else ' hidden'
    return '<div class="%s" lang="%s" data-lang-block="%s"%s>\n%s\n</div>' % (
        cls, lang, lang, hidden, inner)


# ------------------------------------------------------------------------- page bits
MOON_SVG = ('<svg class="moon" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"'
            ' focusable="false"><path fill="currentColor"'
            ' d="M12 3a9 9 0 1 0 9 9c0-.34-.02-.67-.05-1A7 7 0 0 1 12 3z"/></svg>')
SUN_SVG = ('<svg class="sun" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"'
           ' focusable="false"><circle cx="12" cy="12" r="4.2" fill="currentColor"/>'
           '<g stroke="currentColor" stroke-width="1.8" stroke-linecap="round">'
           '<path d="M12 2.6v2.2M12 19.2v2.2M2.6 12h2.2M19.2 12h2.2'
           'M5.4 5.4l1.6 1.6M17 17l1.6 1.6M18.6 5.4L17 7M7 17l-1.6 1.6"/></g></svg>')


def topbar(base, suite):
    """Sticky bar with the brand, language switch and theme toggle."""
    return '\n'.join([
        '<header class="topbar">',
        '  <div class="wrap topbar-inner">',
        '    <a class="brand" href="%sindex.html">' % base,
        '      <span class="brand-mark" aria-hidden="true"></span>',
        '      <span>%s</span>' % esc(suite['name']),
        '    </a>',
        '    <div class="tools">',
        '      <nav class="seg" id="lang-switch" aria-label="Language / Язык">',
        '        <button type="button" data-lang="en" aria-pressed="true" lang="en">EN</button>',
        '        <button type="button" data-lang="ru" aria-pressed="false" lang="ru">RU</button>',
        '      </nav>',
        '      <button type="button" class="icon-btn" id="theme-toggle"'
        ' aria-label="Switch to light theme" data-aria-en="Switch to light theme"'
        ' data-aria-ru="Переключить на светлую тему"'
        ' title="Light / dark theme" data-title-en="Light / dark theme"'
        ' data-title-ru="Светлая / тёмная тема">',
        '        %s%s' % (MOON_SVG, SUN_SVG),
        '      </button>',
        '    </div>',
        '  </div>',
        '</header>',
    ])


def phone(src, w, h, alt_en, alt_ru, cls='', lazy=True):
    """Screenshot inside a rounded 'phone' frame."""
    dims = ' width="%d" height="%d"' % (w, h) if (w and h) else ''
    loading = ' loading="lazy" decoding="async"' if lazy else ''
    return ('<span class="phone%s">'
            '<img src="%s" alt="%s" data-alt-en="%s" data-alt-ru="%s"%s%s>'
            '</span>' % ((' ' + cls) if cls else '', src, attr(alt_en),
                         attr(alt_en), attr(alt_ru), dims, loading))


def screen_paths(slug, shots, base, thumb=False):
    """Yield (thumb_or_screen_url, screen_url, shot, index) for every screenshot."""
    for i, shot in enumerate(shots, 1):
        name = '%s-%02d' % (slug, i)
        screen = '%sassets/screens/%s.png' % (base, name)
        thumb_url = '%sassets/thumbs/%s.jpg' % (base, name)
        yield (thumb_url if thumb else screen), screen, shot, i


def image_dims(path):
    if os.path.isfile(path):
        return png_size(path) or (None, None)
    return (None, None)


def lightbox():
    return '\n'.join([
        '<div class="lb" id="lightbox" role="dialog" aria-modal="true" hidden'
        ' aria-label="Screenshot viewer" data-aria-en="Screenshot viewer"'
        ' data-aria-ru="Просмотр скриншота">',
        '  <button type="button" class="lb-btn lb-close" id="lb-close"'
        ' aria-label="Close" data-aria-en="Close" data-aria-ru="Закрыть">×</button>',
        '  <figure class="lb-figure">',
        '    <img id="lb-img" alt="">',
        '    <figcaption id="lb-cap"></figcaption>',
        '  </figure>',
        '  <button type="button" class="lb-btn lb-prev" id="lb-prev"'
        ' aria-label="Previous screenshot" data-aria-en="Previous screenshot"'
        ' data-aria-ru="Предыдущий скриншот">‹</button>',
        '  <button type="button" class="lb-btn lb-next" id="lb-next"'
        ' aria-label="Next screenshot" data-aria-en="Next screenshot"'
        ' data-aria-ru="Следующий скриншот">›</button>',
        '</div>',
    ])


def footer(base, suite):
    fd = suite['fdroid']
    return '\n'.join([
        '<footer class="foot">',
        '  <div class="wrap foot-inner">',
        '    <span>© %s · %s</span>' % (esc(suite['author']), esc(suite['license'])),
        '    <a href="%s" target="_blank" rel="noopener">%s</a>'
        % (attr(suite['githubProfile']), bi('GitHub', 'GitHub')),
        '    <a href="%srepo/" target="_blank" rel="noopener">%s</a>'
        % (base, bi('F-Droid repository', 'F-Droid репозиторий')),
        '    <a href="%sREADME.md">README.md</a>' % base,
        '    <span class="spacer"></span>',
        '    <span>%s</span>' % bi('No ads, no trackers. Page counter is first-party:'
                                  ' no cookies, no IP stored.',
                                  'Без рекламы и трекеров. Счётчик посещений — свой:'
                                  ' без cookies и без хранения IP.'),
        '  </div>',
        '</footer>',
    ])


def shell(base, lang_key, theme_key, title_en, title_ru, desc_en, desc_ru,
          body, favicon):
    """Full HTML document around a page body."""
    H = []
    H.append('<!DOCTYPE html>')
    H.append('<html lang="en" data-lang="en" data-theme="dark"')
    H.append('      data-title-en="%s" data-title-ru="%s"' % (attr(title_en), attr(title_ru)))
    H.append('      data-desc-en="%s" data-desc-ru="%s">' % (attr(desc_en), attr(desc_ru)))
    H.append('<head>')
    H.append('<meta charset="utf-8">')
    H.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
    H.append('<meta name="color-scheme" content="dark light">')
    H.append('<title>%s</title>' % esc(title_en))
    H.append('<meta name="description" content="%s">' % attr(desc_en))
    H.append('<meta property="og:type" content="website">')
    H.append('<meta property="og:title" content="%s">' % attr(title_en))
    H.append('<meta property="og:description" content="%s">' % attr(desc_en))
    H.append('<link rel="preload" href="%sfonts/InterVariable.woff2" as="font"'
             ' type="font/woff2" crossorigin>' % base)
    H.append('<link rel="stylesheet" href="%sstyle.css">' % base)
    H.append('<link rel="icon" type="image/png" href="%s%s">' % (base, favicon))
    H.append('<script>(function(){var d=document.documentElement;try{'
             'var t=localStorage.getItem(%s);'
             'if(t==="light"||t==="dark")d.setAttribute("data-theme",t);'
             'var l=localStorage.getItem(%s);'
             'if(l==="ru"||l==="en"){d.setAttribute("data-lang",l);d.setAttribute("lang",l);}'
             '}catch(e){}})();</script>' % (json.dumps(theme_key), json.dumps(lang_key)))
    H.append('</head>')
    H.append('<body>')
    H.append(body)
    H.append('')
    H.append(lightbox())
    H.append('')
    H.append('@@COUNTER@@')
    H.append('')
    H.append('@@SCRIPT@@')
    H.append('</body>')
    H.append('</html>')
    return '\n'.join(H) + '\n'


# ------------------------------------------------------------------ landing page
STEPS = [
    ('<b>Add the repository.</b> Tap “Add to F-Droid” on the phone — or scan the QR code in '
     'F-Droid: <b>Settings → Repositories → Scan QR</b>. Manually: <b>Settings → Repositories → +</b> '
     'and paste the address below.',
     '<b>Добавьте репозиторий.</b> Нажмите «Добавить в F-Droid» на телефоне — или отсканируйте '
     'QR-код в F-Droid: <b>Настройки → Репозитории → Сканировать QR</b>. Вручную: '
     '<b>Настройки → Репозитории → +</b> и вставьте адрес ниже.'),
    ('<b>Refresh the list.</b> Open the “Updates” tab in F-Droid and pull down — the apps appear '
     'in the catalog.',
     '<b>Обновите список.</b> Откройте в F-Droid вкладку «Обновления» и потяните вниз — '
     'приложения появятся в каталоге.'),
    ('<b>Install.</b> Open an app and tap “Install”. Updates then arrive as usual, together with '
     'your other repositories.',
     '<b>Установите.</b> Откройте приложение и нажмите «Установить». Обновления дальше приходят '
     'как обычно, вместе с остальными репозиториями.'),
]


def app_card(app, suite):
    slug = app['slug']
    name = esc(app['name'])
    thumbs = []
    for thumb_url, _screen, shot, _i in screen_paths(slug, app['screenshots'][:3], '', thumb=True):
        p = os.path.join(ROOT, 'assets', 'thumbs', '%s-%02d.jpg' % (slug, _i))
        w, h = image_dims(p)
        if w and h:
            w, h = 360, round(h * 360 / w)
        thumbs.append(phone(thumb_url, w, h,
                            shot['caption_en'], shot['caption_ru'],
                            cls='thumb'))
    parts = []
    parts.append('<article class="card">')
    parts.append('  <div class="card-head">')
    parts.append('    <img class="card-icon" src="assets/icons/%s.png" width="56" height="56"'
                 ' alt="%s" data-alt-en="%s icon" data-alt-ru="Иконка %s">'
                 % (slug, attr(name), attr(app['name']), attr(app['name'])))
    parts.append('    <div class="card-title">')
    parts.append('      <h3>%s</h3>' % name)
    parts.append('      <p><span class="ver-num" data-pkg="%s">%s (%s)</span>%s</p>'
                 % (attr(app['packageId']), esc(app['version']), esc(app['versionCode']),
                    (' ' + mcp_badge('mcp-badge')) if app.get('mcp') else ''))
    parts.append('    </div>')
    parts.append('  </div>')
    parts.append('  <p class="card-tagline">%s</p>'
                 % bi(esc(app['tagline_en']), esc(app['tagline_ru'])))
    if thumbs:
        parts.append('  <div class="card-thumbs" aria-hidden="true">%s</div>'
                     % ''.join(thumbs))
    parts.append('  <div class="card-more">')
    parts.append('    <a class="card-link" href="%s/"'
                 ' aria-label="%s" data-aria-en="%s — open the app page"'
                 ' data-aria-ru="%s — открыть страницу приложения">'
                 '%s <span class="card-arrow" aria-hidden="true">→</span></a>'
                 % (slug, attr('%s — open the app page' % app['name']),
                    attr('%s — open the app page' % app['name']),
                    attr('%s — открыть страницу приложения' % app['name']),
                    bi('Open app page', 'Открыть страницу')))
    parts.append('  </div>')
    parts.append('</article>')
    return '\n'.join(parts)


def build_index(data):
    suite = data['suite']
    apps = sorted(data['apps'], key=lambda a: a.get('order', 0))
    meta = data.get('site', {})
    fd = suite['fdroid']
    fp_colon = fd['fingerprintSha256']
    fp_plain = fp_colon.replace(':', '')
    add_url = 'https://fdroid.link/#%s?fingerprint=%s' % (fd['repoUrl'], fp_plain)
    n_apps = len(apps)

    featured_slug = meta.get('featured') or apps[0]['slug']
    featured = next((a for a in apps if a['slug'] == featured_slug), apps[0])
    hero_shot = featured['screenshots'][0]
    hw, hh = image_dims(os.path.join(ROOT, 'assets', 'screens',
                                     '%s-01.png' % featured['slug']))

    title_en = meta.get('title', {}).get('en', suite['name'])
    title_ru = meta.get('title', {}).get('ru', suite['name'])
    desc_en = meta.get('description', {}).get('en', suite['en']['description'])
    desc_ru = meta.get('description', {}).get('ru', suite['ru']['description'])

    B = []
    B.append('<a class="skip" href="#apps">%s</a>'
             % bi('Skip to the app list', 'Перейти к списку приложений'))
    B.append(topbar('', suite))
    B.append('')
    B.append('<main>')
    B.append('<section class="hero">')
    B.append('  <div class="wrap hero-inner">')
    B.append('    <div class="hero-copy">')
    B.append('      <p class="eyebrow"><i aria-hidden="true"></i>%s</p>'
             % bi('Open source · GPL-3.0-only · no ads',
                  'Открытый код · GPL-3.0-only · без рекламы'))
    B.append('      <h1 class="display">%s</h1>'
             % bi('Eight apps,<br>one <em>quiet style</em>.',
                  'Восемь приложений,<br>один <em>спокойный стиль</em>.'))
    B.append('      <p class="lede">%s</p>'
             % bi(esc(suite['en']['tagline']), esc(suite['ru']['tagline'])))
    B.append('      <div class="cta-row">')
    B.append('        <a class="btn btn-primary" href="%s" target="_blank" rel="noopener">%s</a>'
             % (attr(add_url), bi('Add to F-Droid', 'Добавить в F-Droid')))
    B.append('        <a class="btn" href="#apps">%s</a>'
             % bi('Browse the apps', 'Смотреть приложения'))
    B.append('      </div>')
    B.append('      <ul class="facts">')
    B.append('        <li>%s</li>' % bi('%d apps' % n_apps, 'приложений: %d' % n_apps))
    B.append('        <li><a href="%s" target="_blank" rel="noopener">%s</a></li>'
             % (LICENSE_URL, esc(suite['license'])))
    B.append('        <li>%s</li>' % bi('no trackers', 'без трекеров'))
    B.append('        <li>%s</li>' % bi('install from F-Droid', 'установка из F-Droid'))
    B.append('      </ul>')
    B.append('    </div>')
    B.append('    <div class="hero-visual">')
    B.append('      <span class="glow" aria-hidden="true"></span>')
    B.append('      ' + phone('assets/screens/%s-01.png' % featured['slug'], hw, hh,
                               hero_shot['caption_en'], hero_shot['caption_ru'],
                               cls='hero-phone', lazy=False))
    B.append('    </div>')
    B.append('  </div>')
    B.append('</section>')
    B.append('')
    B.append('<section class="section" id="apps">')
    B.append('  <div class="wrap">')
    B.append('    <div class="section-head">')
    B.append('      <h2>%s</h2>' % bi('Apps in the suite', 'Приложения в наборе'))
    B.append('      <p>%s</p>' % bi(esc(suite['en']['description']),
                                      esc(suite['ru']['description'])))
    B.append('      <p class="legend">%s%s</p>'
             % (mcp_badge('mcp-badge'),
                bi(' — this app ships a built-in local MCP server for AI agents.',
                   ' — у приложения есть встроенный локальный MCP-сервер для ИИ-агентов.')))
    B.append('    </div>')
    B.append('    <div class="grid">')
    for a in apps:
        B.append(app_card(a, suite))
    B.append('    </div>')
    B.append('  </div>')
    B.append('</section>')
    B.append('')
    B.append('<section class="section" id="install">')
    B.append('  <div class="wrap">')
    B.append('    <div class="howto">')
    B.append('      <div>')
    B.append('        <h2>%s</h2>' % bi('How to install', 'Как установить'))
    B.append('        <p class="howto-sub">%s</p>'
             % bi('Three steps, once. After that updates arrive like any other repository.',
                  'Три шага один раз. Дальше обновления приходят как из обычного репозитория.'))
    B.append('        <ol class="steps">')
    for en, ru in STEPS:
        B.append('          <li>%s</li>' % bi(en, ru))
    B.append('        </ol>')
    B.append('      </div>')
    B.append('      <div class="qr-block">')
    B.append('        <a class="qr-card" href="repo/index.png" target="_blank" rel="noopener">')
    B.append('          <img src="repo/index.png" width="148" height="148"'
             ' alt="QR code: %s?fingerprint=%s"'
             ' data-alt-en="QR code: %s?fingerprint=%s"'
             ' data-alt-ru="QR-код: %s?fingerprint=%s">'
             % (attr(fd['repoUrl']), fp_plain, attr(fd['repoUrl']), fp_plain,
                attr(fd['repoUrl']), fp_plain))
    B.append('        </a>')
    B.append('        <p class="repo-url">%s<br><a href="repo/" target="_blank" rel="noopener">%s</a></p>'
             % (bi('Repository address', 'Адрес репозитория'), esc(fd['repoUrl'])))
    B.append('        <p class="fp">%s<code>%s</code></p>'
             % (bi('Signing key fingerprint (SHA-256)', 'Отпечаток ключа подписи (SHA-256)'),
                esc(fp_colon)))
    B.append('      </div>')
    B.append('    </div>')
    B.append('  </div>')
    B.append('</section>')
    B.append('</main>')
    B.append('')
    B.append(footer('', suite))
    B.append('')

    return shell('', meta.get('langStorageKey', 'minis-suite-lang'),
                 meta.get('themeStorageKey', 'minis-suite-theme'),
                 title_en, title_ru, desc_en, desc_ru,
                 '\n'.join(B), 'assets/icons/%s.png' % apps[0]['slug'])


# --------------------------------------------------------------------- app page
def build_app(data, app, apps):
    suite = data['suite']
    meta = data.get('site', {})
    fd = suite['fdroid']
    slug = app['slug']
    fp_plain = fd['fingerprintSha256'].replace(':', '')
    add_url = 'https://fdroid.link/#%s?fingerprint=%s' % (fd['repoUrl'], fp_plain)
    links = app['links']

    with open(os.path.join(SITE, 'descriptions', slug + '.en.md'), encoding='utf-8') as fh:
        md_en = fh.read()
    with open(os.path.join(SITE, 'descriptions', slug + '.ru.md'), encoding='utf-8') as fh:
        md_ru = fh.read()
    _, lede_en, body_en = render_md(md_en)
    _, lede_ru, body_ru = render_md(md_ru)

    title_en = '%s — %s · %s' % (app['name'], app['tagline_en'], suite['name'])
    title_ru = '%s — %s · %s' % (app['name'], app['tagline_ru'], suite['name'])
    desc_en = app['shortDescription_en']
    desc_ru = app['shortDescription_ru']

    B = []
    B.append('<a class="skip" href="#screens">%s</a>'
             % bi('Skip to the screenshots', 'Перейти к скриншотам'))
    B.append(topbar('../', suite))
    B.append('')
    B.append('<main>')
    B.append('<section class="app-hero">')
    B.append('  <div class="wrap app-hero-inner">')
    B.append('    <a class="backlink" href="../"><span aria-hidden="true">←</span> %s</a>'
             % bi('All apps', 'Все приложения'))
    B.append('    <div class="app-head">')
    B.append('      <img class="icon" src="../assets/icons/%s.png" width="84" height="84"'
             ' alt="%s" data-alt-en="%s icon" data-alt-ru="Иконка %s">'
             % (slug, attr(app['name']), attr(app['name']), attr(app['name'])))
    B.append('      <div>')
    B.append('        <h1>%s</h1>' % esc(app['name']))
    B.append('        <p class="app-tagline">%s</p>'
             % bi(esc(app['tagline_en']), esc(app['tagline_ru'])))
    B.append('      </div>')
    B.append('    </div>')
    chips = ['<li class="chip-ver"><span class="ver-num" data-pkg="%s">%s (%s)</span></li>'
             % (attr(app['packageId']), esc(app['version']), esc(app['versionCode']))]
    if app.get('mcp'):
        chips.append('<li class="chip-mcp" title="%s" data-title-en="%s" data-title-ru="%s"'
                     ' aria-label="%s" data-aria-en="%s" data-aria-ru="%s"'
                     ' data-en="MCP" data-ru="MCP">MCP</li>'
                     % (attr(MCP_TIP_EN), attr(MCP_TIP_EN), attr(MCP_TIP_RU),
                        attr(MCP_ARIA_EN), attr(MCP_ARIA_EN), attr(MCP_ARIA_RU)))
    chips += ['<li>%s</li>' % esc(c) for c in app.get('categories', [])]
    chips.append('<li>%s</li>' % esc(app['license']))
    B.append('    <ul class="chips">%s</ul>' % ''.join(chips))
    if app.get('mcp'):
        # Legend under the chips: the meaning of the chip must be readable without hover.
        B.append('    <p class="legend mcp-legend">%s%s</p>'
                 % (mcp_badge('mcp-badge'),
                    bi(' — this app ships a built-in local MCP server for AI agents.',
                       ' — у приложения есть встроенный локальный MCP-сервер для ИИ-агентов.')))
    B.append('    <div class="app-actions">')
    B.append('      <a class="btn btn-primary" href="%s" target="_blank" rel="noopener">%s</a>'
             % (attr(add_url), bi('Add to F-Droid', 'Добавить в F-Droid')))
    B.append('      <a class="btn" href="%s" target="_blank" rel="noopener">%s</a>'
             % (attr(links['releases']), bi('Download APK', 'Скачать APK')))
    B.append('      <a class="btn" href="%s" target="_blank" rel="noopener">%s</a>'
             % (attr(links['github']), bi('GitHub', 'GitHub')))
    B.append('      <a class="btn" href="%s" target="_blank" rel="noopener">%s</a>'
             % (attr(links['issues']), bi('Issues', 'Ошибки')))
    B.append('    </div>')
    B.append('  </div>')
    B.append('</section>')
    B.append('')

    shots = app['screenshots']
    if shots:
        B.append('<section class="section" id="screens">')
        B.append('  <div class="wrap">')
        B.append('    <div class="section-head"><h2>%s</h2></div>'
                 % bi('Screenshots', 'Скриншоты'))
        B.append('  </div>')
        B.append('  <div class="wrap">')
        B.append('  <div class="gallery" data-shots="%s">' % slug)
        for screen_url, _s, shot, i in screen_paths(slug, shots, '../'):
            w, h = image_dims(os.path.join(ROOT, 'assets', 'screens',
                                           '%s-%02d.png' % (slug, i)))
            cap_en, cap_ru = shot['caption_en'], shot['caption_ru']
            B.append('    <figure class="shot">')
            B.append('      <a class="shot-link" href="%s" data-group="%s"'
                     ' data-cap-en="%s" data-cap-ru="%s"'
                     ' aria-label="%s" data-aria-en="%s" data-aria-ru="%s">'
                     % (screen_url, slug, attr(cap_en), attr(cap_ru),
                        attr('Enlarge screenshot: %s' % cap_en),
                        attr('Enlarge screenshot: %s' % cap_en),
                        attr('Увеличить скриншот: %s' % cap_ru)))
            B.append('        ' + phone(screen_url, w, h, cap_en, cap_ru))
            B.append('      </a>')
            B.append('      <figcaption>%s</figcaption>' % bi(esc(cap_en), esc(cap_ru)))
            B.append('    </figure>')
        B.append('  </div>')
        B.append('    <p class="gallery-hint">%s</p>'
                 % bi('Swipe for more · tap a screenshot to enlarge.',
                      'Листайте в сторону · нажмите на скриншот, чтобы увеличить.'))
        B.append('  </div>')
        B.append('</section>')
        B.append('')

    B.append('<section class="section" id="about">')
    B.append('  <div class="wrap">')
    B.append('    <div class="section-head"><h2>%s</h2></div>'
             % bi('About this app', 'Об этом приложении'))
    if lede_en or lede_ru:
        B.append(lang_block('en', lede_en, 'lede-block'))
        B.append(lang_block('ru', lede_ru, 'lede-block'))
    if body_en or body_ru:
        B.append(lang_block('en', body_en, 'prose'))
        B.append(lang_block('ru', body_ru, 'prose'))
    B.append('    <dl class="meta-strip">')
    B.append('      <div><dt>%s</dt><dd><code>%s</code></dd></div>'
             % (bi('Package', 'Пакет'), esc(app['packageId'])))
    B.append('      <div><dt>%s</dt><dd><span class="ver-num" data-pkg="%s">%s (%s)</span></dd></div>'
             % (bi('Version', 'Версия'), attr(app['packageId']),
                esc(app['version']), esc(app['versionCode'])))
    B.append('      <div><dt>%s</dt><dd><a href="%s" target="_blank" rel="noopener">%s</a></dd></div>'
             % (bi('License', 'Лицензия'), license_url(app['license']),
                esc(app['license'])))
    B.append('      <div><dt>%s</dt><dd><a href="%s" target="_blank" rel="noopener">%s</a></dd></div>'
             % (bi('Source', 'Исходники'), attr(links['github']), esc(links['github'])))
    B.append('    </dl>')
    B.append('  </div>')
    B.append('</section>')
    B.append('')

    others = [a for a in apps if a['slug'] != slug]
    B.append('<section class="section" id="others">')
    B.append('  <div class="wrap">')
    B.append('    <div class="section-head"><h2>%s</h2></div>'
             % bi('Other apps', 'Другие приложения'))
    B.append('    <div class="others">')
    for o in others:
        B.append('      <a class="other" href="../%s/">' % o['slug'])
        B.append('        <img src="../assets/icons/%s.png" width="40" height="40" alt=""'
                 ' aria-hidden="true">' % o['slug'])
        B.append('        <span><b>%s</b><span>%s</span></span>'
                 % (esc(o['name']), bi(esc(o['tagline_en']), esc(o['tagline_ru']))))
        B.append('        <span class="arrow" aria-hidden="true">→</span>')
        B.append('      </a>')
    B.append('    </div>')
    B.append('  </div>')
    B.append('</section>')
    B.append('</main>')
    B.append('')
    B.append(footer('../', suite))
    B.append('')

    return shell('../', meta.get('langStorageKey', 'minis-suite-lang'),
                 meta.get('themeStorageKey', 'minis-suite-theme'),
                 title_en, title_ru, desc_en, desc_ru,
                 '\n'.join(B), 'assets/icons/%s.png' % slug)


SCRIPT = r'''<script>
(function () {
  var root = document.documentElement;
  var LANG_KEY = '__LANG_KEY__';
  var THEME_KEY = '__THEME_KEY__';
  var currentLang = root.getAttribute('data-lang') === 'ru' ? 'ru' : 'en';

  function store(key, value) {
    try { localStorage.setItem(key, value); } catch (e) {}
  }
  function read(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }

  /* ---------------------------------------------------------------- language */
  function applyLang(lang) {
    var ru = lang === 'ru';
    currentLang = ru ? 'ru' : 'en';
    root.setAttribute('lang', currentLang);
    root.setAttribute('data-lang', currentLang);
    document.title = root.getAttribute(ru ? 'data-title-ru' : 'data-title-en');
    var meta = document.querySelector('meta[name="description"]');
    if (meta) meta.setAttribute('content', root.getAttribute(ru ? 'data-desc-ru' : 'data-desc-en'));

    var nodes = document.querySelectorAll('[data-en][data-ru]');
    for (var i = 0; i < nodes.length; i++) {
      nodes[i].innerHTML = nodes[i].getAttribute(ru ? 'data-ru' : 'data-en');
    }
    var imgs = document.querySelectorAll('[data-alt-en][data-alt-ru]');
    for (var j = 0; j < imgs.length; j++) {
      imgs[j].setAttribute('alt', imgs[j].getAttribute(ru ? 'data-alt-ru' : 'data-alt-en'));
    }
    var titled = document.querySelectorAll('[data-title-en][data-title-ru]');
    for (var k = 0; k < titled.length; k++) {
      titled[k].setAttribute('title', titled[k].getAttribute(ru ? 'data-title-ru' : 'data-title-en'));
    }
    var labelled = document.querySelectorAll('[data-aria-en][data-aria-ru]');
    for (var m = 0; m < labelled.length; m++) {
      labelled[m].setAttribute('aria-label', labelled[m].getAttribute(ru ? 'data-aria-ru' : 'data-aria-en'));
    }
    var blocks = document.querySelectorAll('[data-lang-block]');
    for (var n = 0; n < blocks.length; n++) {
      blocks[n].hidden = blocks[n].getAttribute('data-lang-block') !== currentLang;
    }
    var btns = document.querySelectorAll('.seg button[data-lang]');
    for (var b = 0; b < btns.length; b++) {
      btns[b].setAttribute('aria-pressed', btns[b].getAttribute('data-lang') === currentLang ? 'true' : 'false');
    }
    refreshThemeLabel();
    refreshLightbox();
  }

  var langBox = document.getElementById('lang-switch');
  applyLang(currentLang);
  if (langBox) {
    langBox.addEventListener('click', function (ev) {
      var node = ev.target;
      while (node && node !== langBox && !(node.getAttribute && node.getAttribute('data-lang'))) {
        node = node.parentNode;
      }
      if (!node || node === langBox || !node.getAttribute) return;
      var lang = node.getAttribute('data-lang');
      if (lang !== 'ru' && lang !== 'en') return;
      applyLang(lang);
      store(LANG_KEY, lang);
    });
  }

  /* ------------------------------------------------------------------- theme */
  function refreshThemeLabel() {
    var btn = document.getElementById('theme-toggle');
    if (!btn) return;
    var dark = root.getAttribute('data-theme') === 'dark';
    var ru = currentLang === 'ru';
    var label = dark ? (ru ? 'Переключить на светлую тему' : 'Switch to light theme')
                     : (ru ? 'Переключить на тёмную тему' : 'Switch to dark theme');
    btn.setAttribute('aria-label', label);
    btn.setAttribute('aria-pressed', dark ? 'true' : 'false');
  }
  function applyTheme(mode) {
    root.setAttribute('data-theme', mode === 'light' ? 'light' : 'dark');
    refreshThemeLabel();
  }
  var storedTheme = read(THEME_KEY);
  applyTheme(storedTheme === 'light' ? 'light' : 'dark');
  var themeBtn = document.getElementById('theme-toggle');
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      applyTheme(next);
      store(THEME_KEY, next);
    });
  }

  /* ---------------------------------------------------------------- lightbox */
  var lb = document.getElementById('lightbox');
  var lbImg = document.getElementById('lb-img');
  var lbCap = document.getElementById('lb-cap');
  var lbPrev = document.getElementById('lb-prev');
  var lbNext = document.getElementById('lb-next');
  var lbClose = document.getElementById('lb-close');
  var group = [];
  var pos = 0;
  var opener = null;

  function caption(el) {
    return el.getAttribute(currentLang === 'ru' ? 'data-cap-ru' : 'data-cap-en') || '';
  }
  function refreshLightbox() {
    if (!lb || lb.hidden) return;
    var el = group[pos];
    if (!el) return;
    var cap = caption(el);
    lbImg.alt = cap;
    lbCap.textContent = cap;
  }
  function show(i) {
    if (!group.length) return;
    pos = (i + group.length) % group.length;
    var el = group[pos];
    lbImg.src = el.getAttribute('href');
    var cap = caption(el);
    lbImg.alt = cap;
    lbCap.textContent = cap;
    var many = group.length > 1;
    lbPrev.hidden = !many;
    lbNext.hidden = !many;
  }
  function openLightbox(link) {
    group = Array.prototype.slice.call(
      document.querySelectorAll('.shot-link[data-group="' + link.getAttribute('data-group') + '"]'));
    var start = group.indexOf(link);
    opener = link;
    show(start < 0 ? 0 : start);
    lb.hidden = false;
    document.body.classList.add('lb-open');
    lbClose.focus();
  }
  function closeLightbox() {
    lb.hidden = true;
    lbImg.removeAttribute('src');
    document.body.classList.remove('lb-open');
    if (opener && opener.focus) opener.focus();
    opener = null;
  }

  if (lb) {
    document.addEventListener('click', function (ev) {
      var node = ev.target;
      while (node && node !== document && !(node.classList && node.classList.contains('shot-link'))) {
        node = node.parentNode;
      }
      if (node && node !== document && node.classList && node.classList.contains('shot-link')) {
        ev.preventDefault();
        openLightbox(node);
      }
    });
    lbClose.addEventListener('click', closeLightbox);
    lbPrev.addEventListener('click', function () { show(pos - 1); });
    lbNext.addEventListener('click', function () { show(pos + 1); });
    lb.addEventListener('click', function (ev) { if (ev.target === lb) closeLightbox(); });
    document.addEventListener('keydown', function (ev) {
      if (lb.hidden) return;
      if (ev.key === 'Escape') { closeLightbox(); }
      else if (ev.key === 'ArrowLeft') { show(pos - 1); }
      else if (ev.key === 'ArrowRight') { show(pos + 1); }
    });
  }
})();
</script>'''


COUNTER = r'''<script>
(function () {
  var EP = 'https://198.245.56.107.sslip.io/c/hit';
  var PAGE = '__PAGE__';
  function lang() {
    try {
      var d = document.documentElement.getAttribute('data-lang');
      if (d === 'ru' || d === 'en') return d;
      var l = localStorage.getItem('minis-suite-lang');
      if (l === 'ru' || l === 'en') return l;
    } catch (e) {}
    return 'en';
  }
  function send(event) {
    try {
      var body = JSON.stringify({p: PAGE, e: event, l: lang()});
      if (navigator.sendBeacon) {
        var blob = new Blob([body], {type: 'text/plain;charset=UTF-8'});
        if (navigator.sendBeacon(EP, blob)) return;
      }
      if (window.fetch) {
        fetch(EP, {method: 'POST', body: body, keepalive: true, mode: 'cors',
                   headers: {'Content-Type': 'text/plain;charset=UTF-8'}})
          .catch(function () {});
      }
    } catch (e) {}
  }
  send('view');
  try {
    document.addEventListener('click', function (ev) {
      var node = ev.target;
      while (node && node !== document && !(node.tagName === 'A' && node.href)) {
        node = node.parentNode;
      }
      if (!node || node === document) return;
      var href = node.href || '';
      if ((href.indexOf('github.com/agaruppa/') >= 0 && href.indexOf('/releases') >= 0) ||
          href.indexOf('agaruppa.github.io/fdroid/repo/') >= 0 ||
          /\.apk([?#]|$)/i.test(href)) {
        send('dl');
      }
    }, true);
  } catch (e) {}
})();
</script>'''

def render_all(data):
    """Return {relative path: html} for every generated page."""
    meta = data.get('site', {})
    script = (SCRIPT
              .replace('__LANG_KEY__', meta.get('langStorageKey', 'minis-suite-lang'))
              .replace('__THEME_KEY__', meta.get('themeStorageKey', 'minis-suite-theme')))
    apps = sorted(data['apps'], key=lambda a: a.get('order', 0))
    pages = {'index.html': build_index(data).replace('@@SCRIPT@@', script)
             .replace('@@COUNTER@@', COUNTER.replace('__PAGE__', 'index'))}
    for app in apps:
        pages['%s/index.html' % app['slug']] = (
            build_app(data, app, apps).replace('@@SCRIPT@@', script)
            .replace('@@COUNTER@@', COUNTER.replace('__PAGE__', app['slug'])))
    return pages


def apply_repo_versions(data):
    """Overwrite every app's version/versionCode with the repo index values.

    Returns a list of human-readable drift notes (index.json vs repo/index-v1.json).
    """
    repo = load_repo_versions()
    drift = []
    for app in data['apps']:
        pkg = app['packageId']
        if pkg not in repo:
            die('package %s (%s) is not present in %s — the showcase cannot show a '
                'version that the repository does not publish'
                % (pkg, app['slug'], os.path.relpath(REPO_INDEX, ROOT)))
        version, code = repo[pkg]
        if str(app.get('version')) != version or app.get('versionCode') != code:
            drift.append('%s (%s): site/index.json says %s (%s), repo/index-v1.json has %s (%s)'
                         % (app['slug'], pkg, app.get('version'), app.get('versionCode'),
                            version, code))
        app['version'] = version
        app['versionCode'] = code
    return drift


def main():
    with open(os.path.join(SITE, 'index.json'), encoding='utf-8') as fh:
        data = json.load(fh)
    drift = apply_repo_versions(data)
    pages = render_all(data)
    if '--check' in sys.argv:
        bad = 0
        for rel, page in sorted(pages.items()):
            path = os.path.join(ROOT, rel)
            if not os.path.isfile(path):
                print('%s is missing' % rel)
                bad += 1
                continue
            with open(path, encoding='utf-8') as fh:
                old = fh.read()
            if old != page:
                print('%s DIFFERS from the generated output' % rel)
                bad += 1
        if drift:
            print('WARNING: site/index.json is out of sync with repo/index-v1.json '
                  '(pages are built from the repository index anyway):')
            for line in drift:
                print('  ' + line)
            bad += 1
        if bad:
            return 1
        print('%d pages up to date, versions match repo/index-v1.json' % len(pages))
        return 0
    for line in drift:
        sys.stderr.write('build.py: warning: %s (page uses the repository index value)\n'
                         % line)
    for rel, page in sorted(pages.items()):
        path = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(path) or ROOT, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(page)
        print('wrote %s (%d bytes)' % (rel, len(page.encode('utf-8'))))
    return 0


if __name__ == '__main__':
    sys.exit(main())
