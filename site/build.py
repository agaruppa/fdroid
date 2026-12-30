#!/usr/bin/env python3
"""Generate the bilingual Minis App Suite catalog page (index.html) from site/index.json
and site/descriptions/<slug>.{en,ru}.md.

Usage:
    python3 site/build.py            # writes <site-root>/index.html
    python3 site/build.py --check    # exit 1 if index.html would change (idempotency test)

Only the Python standard library is used. The script is deterministic: running it twice
on the same input produces byte-identical output.

Layout expected:
    <site-root>/site/index.json
    <site-root>/site/descriptions/<slug>.en.md, <slug>.ru.md
    <site-root>/style.css               (hand-written, not generated)
    <site-root>/assets/{icons,thumbs,screens}/...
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

# Sections of description.*.md that the site drops: the gallery and the link block are
# rendered from index.json instead (and the gallery only lists approved screenshots).
DROP_SECTIONS = {
    'screenshots', 'скриншоты',
    'download & links', 'скачать и ссылки',
}
LEDE_SECTIONS = {'summary', 'краткое описание'}

LICENSE_URL = 'https://www.gnu.org/licenses/gpl-3.0.html'


# --------------------------------------------------------------------------- helpers
def esc(text):
    """Escape for HTML text nodes."""
    return html.escape(str(text), quote=False)


def attr(text):
    """Escape for a double-quoted HTML attribute value."""
    return (html.escape(str(text), quote=True)
            .replace('\n', '&#10;').replace('\r', ''))


def bi(en, ru, tag='span', cls=None, extra=''):
    """Bilingual element: markup carried in data-en/data-ru, English as default content.

    Values may contain simple inline HTML (<b>, <br>); the page script assigns them via
    innerHTML, so entities are decoded back to markup on language switch.
    """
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
            continue  # inline images (the icon) are rendered by the card itself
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
    """Split a description markdown into (title, lede_html, body_html).

    The 'Summary' section becomes the card lede; the remaining sections (except the
    dropped ones) are rendered into the collapsible body.
    """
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


# ------------------------------------------------------------------------- page bits
def lang_block(lang, inner, cls):
    hidden = '' if lang == 'en' else ' hidden'
    return '<div class="%s" lang="%s" data-lang-block="%s"%s>\n%s\n</div>' % (
        cls, lang, lang, hidden, inner)


def gallery(app, slug):
    """Thumbnails with captions; each links to the full-size PNG for the lightbox."""
    shots = app['screenshots']
    if not shots:
        return ''
    figs = []
    for i, shot in enumerate(shots, 1):
        base = '%s-%02d' % (slug, i)
        screen = 'assets/screens/%s.png' % base
        thumb = 'assets/thumbs/%s.jpg' % base
        cap_en, cap_ru = shot['caption_en'], shot['caption_ru']
        w = h = None
        p = os.path.join(ROOT, 'assets', 'screens', base + '.png')
        if os.path.isfile(p):
            w, h = png_size(p)
        th_h = round(h * 360 / w) if (w and h) else None
        dims = ' width="360" height="%d"' % th_h if th_h else ''
        figs.append(
            '  <figure class="shot">\n'
            '    <a class="shot-link" href="%s" data-group="%s" data-cap-en="%s" data-cap-ru="%s">\n'
            '      <img src="%s" alt="%s" data-alt-en="%s" data-alt-ru="%s"%s'
            ' loading="lazy" decoding="async">\n'
            '    </a>\n'
            '    <figcaption>%s</figcaption>\n'
            '  </figure>' % (
                screen, slug, attr(cap_en), attr(cap_ru),
                thumb, attr(cap_en), attr(cap_en), attr(cap_ru), dims,
                bi(esc(cap_en), esc(cap_ru))))
    return ('<div class="shots" role="group" data-shots="%s">\n%s\n</div>'
            % (slug, '\n'.join(figs)))


def card(app, suite):
    slug = app['slug']
    name = esc(app['name'])
    links = app['links']
    fp = suite['fdroid']['fingerprintSha256'].replace(':', '')
    add_url = 'https://fdroid.link/#%s?fingerprint=%s' % (suite['fdroid']['repoUrl'], fp)

    with open(os.path.join(SITE, 'descriptions', slug + '.en.md'), encoding='utf-8') as fh:
        md_en = fh.read()
    with open(os.path.join(SITE, 'descriptions', slug + '.ru.md'), encoding='utf-8') as fh:
        md_ru = fh.read()
    _, lede_en, body_en = render_md(md_en)
    _, lede_ru, body_ru = render_md(md_ru)

    chips = ''.join('<li>%s</li>' % esc(c) for c in app.get('categories', []))
    parts = []
    parts.append('<article class="app" id="%s" aria-labelledby="name-%s">' % (slug, slug))
    parts.append('  <div class="app-head">')
    parts.append('    <img class="icon" src="assets/icons/%s.png" width="72" height="72"'
                 ' alt="%s icon" data-alt-en="%s icon" data-alt-ru="Иконка %s">'
                 % (slug, attr(app['name']), attr(app['name']), attr(app['name'])))
    parts.append('    <div class="app-title">')
    parts.append('      <h3 id="name-%s">%s</h3>' % (slug, name))
    parts.append('      <p class="pkg"><code>%s</code></p>' % esc(app['packageId']))
    parts.append('      <p class="ver">%s <span class="ver-num" data-pkg="%s">%s (%s)</span></p>'
                 % (bi('Version', 'Версия'), attr(app['packageId']),
                    esc(app['version']), esc(app['versionCode'])))
    parts.append('    </div>')
    parts.append('  </div>')
    if chips:
        parts.append('  <ul class="chips" aria-label="%s">%s</ul>'
                     % (attr('Categories'), chips))
    parts.append('  <p class="tagline">%s</p>'
                 % bi(esc(app['tagline_en']), esc(app['tagline_ru'])))
    if lede_en or lede_ru:
        parts.append(lang_block('en', lede_en, 'lede'))
        parts.append(lang_block('ru', lede_ru, 'lede'))
    gal = gallery(app, slug)
    if gal:
        parts.append(gal)
    parts.append('  <p class="links">')
    parts.append('    <a class="btn btn-primary" href="%s" target="_blank" rel="noopener">%s</a>'
                 % (attr(add_url), bi('Add to F-Droid', 'Добавить в F-Droid')))
    parts.append('    <a class="btn" href="%s" target="_blank" rel="noopener">%s</a>'
                 % (attr(links['releases']), bi('Download APK', 'Скачать APK')))
    parts.append('    <a class="btn btn-ghost" href="%s" target="_blank" rel="noopener">%s</a>'
                 % (attr(links['github']), bi('Source code', 'Исходники')))
    parts.append('    <a class="btn btn-ghost" href="%s" target="_blank" rel="noopener">%s</a>'
                 % (attr(links['issues']), bi('Issues', 'Ошибки')))
    parts.append('    <a class="btn btn-ghost" href="%s">%s</a>'
                 % (attr(links['fdroidAppPage']), bi('F-Droid page', 'Страница в F-Droid')))
    parts.append('  </p>')
    if body_en or body_ru:
        parts.append('  <details class="more">')
        parts.append('    <summary>%s</summary>' % bi('Full description', 'Подробное описание'))
        parts.append(lang_block('en', body_en, 'md'))
        parts.append(lang_block('ru', body_ru, 'md'))
        parts.append('  </details>')
    parts.append('</article>')
    return '\n'.join(parts)


STEPS = [
    ('<b>Add the repository.</b> Tap the “Add to F-Droid” button on the phone with F-Droid '
     'installed — or scan the QR code in F-Droid: <b>Settings → Repositories → Scan QR</b> '
     '(or manually: <b>Settings → Repositories → +</b> and paste the address from '
     '“Technical details” below).',
     '<b>Добавьте репозиторий.</b> Нажмите кнопку «Добавить в F-Droid» на телефоне с '
     'установленным F-Droid — или отсканируйте QR-код в F-Droid: <b>Настройки → Репозитории '
     '→ Сканировать QR</b> (либо вручную: <b>Настройки → Репозитории → +</b> и вставьте '
     'адрес из раздела «Технические подробности» внизу).'),
    ('<b>Refresh the list.</b> In F-Droid open the “Updates” tab and pull down — the repository '
     'refreshes and the apps appear in the list.',
     '<b>Обновите список.</b> В F-Droid откройте вкладку «Обновления» и потяните вниз — '
     'репозиторий обновится, приложения появятся в списке.'),
    ('<b>Install the app.</b> Find the app in F-Droid and tap “Install”. After that, updates '
     'arrive as usual, together with your other repositories.',
     '<b>Установите приложение.</b> Найдите нужное приложение в F-Droid и нажмите '
     '«Установить». Дальше обновления будут приходить как обычно, вместе с остальными '
     'репозиториями.'),
]

NOTICE = (
    'These apps are free and non-commercial — I only wanted to share them. They are not in the '
    'official F-Droid catalog: it requires at least six months of public development, and I am '
    'not playing that game. They are distributed only from my repository: install from there if '
    'you want them, or just move on.',
    'Приложения бесплатные, сделаны не для заработка — я просто хотел ими поделиться. В '
    'официальный каталог F-Droid они не попали: там требуют минимум полгода публичной '
    'разработки, а в эти игры я не играю. Приложения распространяются только из моего '
    'репозитория: кто хочет — ставит оттуда, кому не подходит — проходит мимо.')


def build_page(data):
    suite = data['suite']
    apps = sorted(data['apps'], key=lambda a: a.get('order', 0))
    meta = data.get('site', {})
    fd = suite['fdroid']
    fp_colon = fd['fingerprintSha256']
    fp_plain = fp_colon.replace(':', '')
    add_url = 'https://fdroid.link/#%s?fingerprint=%s' % (fd['repoUrl'], fp_plain)
    n_apps = len(apps)

    title_en = meta.get('title', {}).get('en', suite['name'])
    title_ru = meta.get('title', {}).get('ru', suite['name'])
    desc_en = meta.get('description', {}).get('en', suite['en']['description'])
    desc_ru = meta.get('description', {}).get('ru', suite['ru']['description'])

    H = []
    H.append('<!DOCTYPE html>')
    H.append('<html lang="en" data-lang="en" data-theme="auto"')
    H.append('      data-title-en="%s" data-title-ru="%s"' % (attr(title_en), attr(title_ru)))
    H.append('      data-desc-en="%s" data-desc-ru="%s">' % (attr(desc_en), attr(desc_ru)))
    H.append('<head>')
    H.append('<meta charset="utf-8">')
    H.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
    H.append('<meta name="color-scheme" content="light dark">')
    H.append('<title>%s</title>' % esc(title_en))
    H.append('<meta name="description" content="%s">' % attr(desc_en))
    H.append('<meta property="og:type" content="website">')
    H.append('<meta property="og:title" content="%s">' % attr(title_en))
    H.append('<meta property="og:description" content="%s">' % attr(desc_en))
    H.append('<link rel="stylesheet" href="style.css">')
    H.append('<link rel="icon" type="image/png" href="assets/icons/minis-launcher.png">')
    H.append('</head>')
    H.append('<body>')
    H.append('<a class="skip" href="#apps">%s</a>'
             % bi('Skip to the app list', 'Перейти к списку приложений'))
    H.append('')

    # ---- header ---------------------------------------------------------
    H.append('<header class="hero">')
    H.append('  <div class="hero-top">')
    H.append('    <h1>%s</h1>' % esc(suite['name']))
    H.append('    <div class="tools">')
    H.append('      <nav class="lang" id="lang-switch" hidden aria-label="Language / Язык">')
    H.append('        <button type="button" class="lang-btn" data-lang="en"'
             ' aria-pressed="true" lang="en">EN</button>')
    H.append('        <button type="button" class="lang-btn" data-lang="ru"'
             ' aria-pressed="false" lang="ru">RU</button>')
    H.append('      </nav>')
    H.append('      <button type="button" class="theme-btn" id="theme-toggle" hidden'
             ' aria-label="Toggle dark theme" data-aria-en="Toggle dark theme"'
             ' data-aria-ru="Переключить тёмную тему"'
             ' title="Light / dark theme" data-title-en="Light / dark theme"'
             ' data-title-ru="Светлая / тёмная тема">')
    H.append('        <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"'
             ' focusable="false"><path fill="currentColor"'
             ' d="M12 3a9 9 0 1 0 9 9c0-.34-.02-.67-.05-1A7 7 0 0 1 12 3z"/></svg>')
    H.append('      </button>')
    H.append('    </div>')
    H.append('  </div>')
    H.append('  <p class="lead">%s</p>'
             % bi(esc(suite['en']['tagline']), esc(suite['ru']['tagline'])))
    H.append('  <p class="suite-desc">%s</p>'
             % bi(esc(suite['en']['description']), esc(suite['ru']['description'])))
    H.append('  <ul class="badges">')
    H.append('    <li class="badge badge-accent">%s</li>'
             % bi('no ads · no trackers', 'без рекламы и слежки'))
    H.append('    <li class="badge">%s</li>'
             % bi('%d apps' % n_apps, 'приложений: %d' % n_apps))
    H.append('    <li class="badge"><a href="%s" target="_blank" rel="noopener">%s</a></li>'
             % (LICENSE_URL, esc(suite['license'])))
    H.append('    <li class="badge">%s</li>'
             % bi('100% open source', '100% открытый код'))
    H.append('  </ul>')
    H.append('  <nav class="hero-links" aria-label="Links / Ссылки">')
    H.append('    <a href="%s" target="_blank" rel="noopener">%s</a>'
             % (attr(suite['githubProfile']), bi('GitHub profile', 'Профиль GitHub')))
    H.append('    <a href="%s" target="_blank" rel="noopener">%s</a>'
             % (attr(fd['landingPage']), bi('F-Droid landing page', 'F-Droid страница')))
    H.append('    <a href="%s" target="_blank" rel="noopener">%s</a>'
             % (attr(fd['githubRepo']), bi('Site &amp; repo source', 'Исходники сайта и репо')))
    H.append('  </nav>')
    H.append('  <div class="addbox">')
    H.append('    <a class="btn btn-primary" href="%s" target="_blank" rel="noopener">%s</a>'
             % (attr(add_url), bi('Add to F-Droid', 'Добавить в F-Droid')))
    H.append('    <a class="qr" href="repo/index.png" title="Repository QR code"'
             ' data-title-en="Repository QR code" data-title-ru="QR-код репозитория">')
    H.append('      <img src="repo/index.png" width="150" height="150"'
             ' alt="QR code: %s?fingerprint=%s"'
             ' data-alt-en="QR code: %s?fingerprint=%s"'
             ' data-alt-ru="QR-код: %s?fingerprint=%s">'
             % (attr(fd['repoUrl']), fp_plain, attr(fd['repoUrl']), fp_plain,
                attr(fd['repoUrl']), fp_plain))
    H.append('    </a>')
    H.append('  </div>')
    H.append('  <p class="hint">%s</p>' % bi(
        'The button opens F-Droid on your phone. The QR code can be scanned in F-Droid: '
        '<b>Settings → Repositories → Scan QR</b>.',
        'Кнопка открывает F-Droid на телефоне. QR можно отсканировать в F-Droid: '
        '<b>Настройки → Репозитории → Сканировать QR</b>.'))
    H.append('</header>')
    H.append('')

    # ---- main -----------------------------------------------------------
    H.append('<main>')
    H.append('<aside class="notice" role="note">')
    H.append('  <p>%s</p>' % bi(esc(NOTICE[0]), esc(NOTICE[1])))
    H.append('</aside>')
    H.append('')
    H.append('<section class="steps" aria-labelledby="howto">')
    H.append('  <h2 id="howto">%s</h2>'
             % bi('How to install — three steps', 'Как установить — три шага'))
    H.append('  <ol>')
    for en, ru in STEPS:
        H.append('    <li>%s</li>' % bi(en, ru))
    H.append('  </ol>')
    H.append('  <p class="nofdroid">%s' % bi(
        'No F-Droid? The APK can be downloaded directly from GitHub:',
        'F-Droid нет? APK можно скачать напрямую с GitHub:'))
    H.append('    ' + ', '.join(
        '<a href="%s" target="_blank" rel="noopener">%s</a>'
        % (attr(a['links']['releases']), esc(a['name'])) for a in apps) + '.')
    H.append('    %s' % bi(
        'When installing an APK manually, Android will ask you to allow installation from that '
        'source.',
        'При установке APK вручную Android попросит разрешить установку из этого источника.',
        cls='muted'))
    H.append('  </p>')
    H.append('</section>')
    H.append('')
    H.append('<section id="apps" aria-labelledby="apps-title">')
    H.append('  <h2 id="apps-title">%s</h2>'
             % bi('Apps in this catalog', 'Приложения в каталоге'))
    H.append('  <ul class="app-index">')
    for a in apps:
        H.append('    <li><a href="#%s">%s</a></li>' % (a['slug'], esc(a['name'])))
    H.append('  </ul>')
    for a in apps:
        H.append('')
        H.append(card(a, suite))
    H.append('</section>')
    H.append('')

    # ---- technical details ----------------------------------------------
    H.append('<section class="tech" aria-labelledby="tech-title">')
    H.append('  <h2 id="tech-title">%s</h2>'
             % bi('Technical details', 'Технические подробности'))
    H.append('  <p><span>%s</span><br>'
             % bi('Repository address (to add it manually in F-Droid: '
                  '<b>Settings → Repositories → +</b>):',
                  'Адрес репозитория (для добавления вручную в F-Droid: '
                  '<b>Настройки → Репозитории → +</b>):'))
    H.append('    <code class="url">%s</code></p>' % esc(fd['repoUrl']))
    H.append('  <p><span>%s</span><br>'
             % bi('Repository signing key fingerprint (SHA-256) — verify it in F-Droid after '
                  'adding:',
                  'Отпечаток ключа подписи репозитория (SHA-256) — сверьте его в F-Droid после '
                  'добавления:'))
    H.append('    <code class="fp">%s</code></p>' % esc(fp_colon))
    H.append('  <p>%s</p>' % bi('Index files and service links:',
                                'Файлы индекса и служебные ссылки:'))
    H.append('  <ul>')
    H.append('    <li><a href="repo/index.html">repo/index.html</a> — %s</li>'
             % bi('the repository page generated by fdroidserver',
                  'страница репозитория, сгенерированная fdroidserver'))
    H.append('    <li><a href="repo/index-v1.json">repo/index-v1.json</a> · '
             '<a href="repo/index-v1.jar">repo/index-v1.jar</a> — %s</li>'
             % bi('index v1 (signed)', 'индекс v1 (подписанный)'))
    H.append('    <li><a href="repo/index-v2.json">repo/index-v2.json</a> — %s</li>'
             % bi('index v2', 'индекс v2'))
    H.append('    <li><a href="repo/index.xml">repo/index.xml</a> — %s</li>'
             % bi('the legacy XML index', 'старый XML-индекс'))
    H.append('    <li><a href="repo/index.png">repo/index.png</a> — %s</li>'
             % bi('repository QR code', 'QR-код репозитория'))
    H.append('    <li><a href="obtainium.json">obtainium.json</a> — %s</li>'
             % bi('Obtainium app list', 'список приложений для Obtainium'))
    H.append('    <li><a href="README.md">README.md</a> — %s</li>'
             % bi('how a new version is published and how to add an app',
                  'как выпускается новая версия и как добавить приложение'))
    H.append('    <li><a href="site/build.py">site/build.py</a> — %s</li>'
             % bi('the generator that builds this page from site/index.json',
                  'генератор, собирающий эту страницу из site/index.json'))
    H.append('  </ul>')
    H.append('  <div class="table-wrap">')
    H.append('  <table>')
    H.append('    <thead><tr><th>%s</th><th>%s</th><th>%s</th></tr></thead>'
             % (bi('Package', 'Пакет'), bi('App', 'Приложение'), bi('Version', 'Версия')))
    H.append('    <tbody>')
    for a in apps:
        H.append('      <tr><td><code>%s</code></td><td><a href="#%s">%s</a> — %s</td>'
                 '<td class="ver-num" data-pkg="%s">%s (%s)</td></tr>'
                 % (esc(a['packageId']), a['slug'], esc(a['name']),
                    bi(esc(a['tagline_en']), esc(a['tagline_ru'])),
                    attr(a['packageId']), esc(a['version']), esc(a['versionCode'])))
    H.append('    </tbody>')
    H.append('  </table>')
    H.append('  </div>')
    H.append('  <p class="muted">%s</p>' % bi(
        'All apps are released under GNU GPL-3.0-only; the source code is in the GitHub '
        'repositories listed above. The APKs in this repository are signed with the author’s key.',
        'Все приложения распространяются под GNU GPL-3.0-only, исходный код — в перечисленных '
        'выше репозиториях GitHub. APK в этом репозитории подписаны ключом автора.'))
    H.append('</section>')
    H.append('</main>')
    H.append('')
    H.append('<footer>')
    H.append('  <p>%s · <a href="%s" target="_blank" rel="noopener">%s</a></p>'
             % (esc(suite['author']), attr(fd['githubRepo']),
                bi('source of the site and the repository on GitHub',
                   'исходники сайта и репозитория на GitHub')))
    H.append('</footer>')
    H.append('')

    # ---- lightbox -------------------------------------------------------
    H.append('<div class="lb" id="lightbox" role="dialog" aria-modal="true" hidden'
             ' aria-label="Screenshot viewer" data-aria-en="Screenshot viewer"'
             ' data-aria-ru="Просмотр скриншота">')
    H.append('  <button type="button" class="lb-btn lb-close" id="lb-close"'
             ' aria-label="Close" data-aria-en="Close" data-aria-ru="Закрыть">×</button>')
    H.append('  <figure class="lb-figure">')
    H.append('    <img id="lb-img" src="" alt="">')
    H.append('    <figcaption id="lb-cap"></figcaption>')
    H.append('  </figure>')
    H.append('  <div class="lb-nav">')
    H.append('    <button type="button" class="lb-btn lb-prev" id="lb-prev"'
             ' aria-label="Previous screenshot" data-aria-en="Previous screenshot"'
             ' data-aria-ru="Предыдущий скриншот">‹</button>')
    H.append('    <button type="button" class="lb-btn lb-next" id="lb-next"'
             ' aria-label="Next screenshot" data-aria-en="Next screenshot"'
             ' data-aria-ru="Следующий скриншот">›</button>')
    H.append('  </div>')
    H.append('</div>')
    H.append('')
    H.append('@@SCRIPT@@')
    H.append('</body>')
    H.append('</html>')
    return '\n'.join(H) + '\n'

SCRIPT = r'''<script>
(function () {
  var root = document.documentElement;
  var LANG_KEY = '__LANG_KEY__';
  var THEME_KEY = '__THEME_KEY__';

  function store(key, value) {
    try { localStorage.setItem(key, value); } catch (e) {}
  }
  function read(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }

  /* ---------------------------------------------------------------- language */
  var currentLang = 'en';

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
    var btns = document.querySelectorAll('.lang-btn');
    for (var b = 0; b < btns.length; b++) {
      btns[b].setAttribute('aria-pressed', btns[b].getAttribute('data-lang') === currentLang ? 'true' : 'false');
    }
    if (typeof refreshLightbox === 'function') refreshLightbox();
  }

  var langBox = document.getElementById('lang-switch');
  applyLang(read(LANG_KEY) === 'ru' ? 'ru' : 'en');
  if (langBox) {
    langBox.hidden = false;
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
  var darkQuery = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
  function effectiveTheme() {
    var t = root.getAttribute('data-theme');
    if (t === 'dark' || t === 'light') return t;
    return (darkQuery && darkQuery.matches) ? 'dark' : 'light';
  }
  function applyTheme(mode) {
    root.setAttribute('data-theme', mode);
    var btn = document.getElementById('theme-toggle');
    if (btn) {
      var next = effectiveTheme() === 'dark' ? 'light' : 'dark';
      btn.setAttribute('data-next', next);
      btn.setAttribute('aria-pressed', effectiveTheme() === 'dark' ? 'true' : 'false');
    }
  }
  var storedTheme = read(THEME_KEY);
  applyTheme(storedTheme === 'dark' || storedTheme === 'light' ? storedTheme : 'auto');
  if (darkQuery && darkQuery.addEventListener) {
    darkQuery.addEventListener('change', function () {
      if (root.getAttribute('data-theme') === 'auto') applyTheme('auto');
    });
  }
  var themeBtn = document.getElementById('theme-toggle');
  if (themeBtn) {
    themeBtn.hidden = false;
    themeBtn.addEventListener('click', function () {
      var next = effectiveTheme() === 'dark' ? 'light' : 'dark';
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


def main():
    with open(os.path.join(SITE, 'index.json'), encoding='utf-8') as fh:
        data = json.load(fh)
    meta = data.get('site', {})
    script = (SCRIPT
              .replace('__LANG_KEY__', meta.get('langStorageKey', 'minis-suite-lang'))
              .replace('__THEME_KEY__', meta.get('themeStorageKey', 'minis-suite-theme')))
    page = build_page(data).replace('@@SCRIPT@@', script)
    if '--check' in sys.argv:
        if not os.path.isfile(OUT):
            print('index.html is missing')
            return 1
        with open(OUT, encoding='utf-8') as fh:
            old = fh.read()
        if old == page:
            print('index.html is up to date (%d bytes)' % len(page.encode('utf-8')))
            return 0
        print('index.html DIFFERS from the generated output')
        return 1
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(page)
    print('wrote %s (%d bytes)' % (OUT, len(page.encode('utf-8'))))
    return 0


if __name__ == '__main__':
    sys.exit(main())
