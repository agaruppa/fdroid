#!/usr/bin/env python3
"""Build site assets (icons, thumbnails, full-size screenshots) from the content pack.

Usage: python3 site/make_assets.py <content-pack-dir> [<site-root>]

  <content-pack-dir>  directory with index.json + <slug>/icon.png + <slug>/screenshots/*.png
  <site-root>         site directory that receives assets/ (default: parent of the script dir)

Only the screenshots listed in site/index.json are converted, so removing an entry from
index.json also removes its files from the published site.

Requires Pillow (apk add py3-pillow).
"""
import json
import os
import sys

from PIL import Image

THUMB_W = 360
THUMB_Q = 80
SCREEN_W = 720
ICON_SIZE = 512


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    pack = os.path.abspath(sys.argv[1])
    script_dir = os.path.dirname(os.path.abspath(__file__))
    site = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(script_dir)
    index_path = os.path.join(script_dir, 'index.json')
    with open(index_path, encoding='utf-8') as fh:
        data = json.load(fh)

    assets = os.path.join(site, 'assets')
    dirs = {k: os.path.join(assets, k) for k in ('icons', 'thumbs', 'screens')}
    for d in dirs.values():
        os.makedirs(d, exist_ok=True)

    icon_override = os.path.join(site, 'icons')
    total = 0
    for app in data['apps']:
        slug = app['slug']
        # --- icon -------------------------------------------------------
        src_icon = os.path.join(icon_override, slug + '.png')
        if not os.path.isfile(src_icon):
            src_icon = os.path.join(pack, app['icon'])
        im = Image.open(src_icon).convert('RGBA')
        if im.size != (ICON_SIZE, ICON_SIZE):
            im = im.resize((ICON_SIZE, ICON_SIZE), Image.LANCZOS)
        out = os.path.join(dirs['icons'], slug + '.png')
        im.save(out, 'PNG', optimize=True)
        total += os.path.getsize(out)

        # --- screenshots ------------------------------------------------
        for i, shot in enumerate(app['screenshots'], 1):
            src = os.path.join(pack, shot['file'])
            base = '%s-%02d' % (slug, i)
            img = Image.open(src).convert('RGB')
            w, h = img.size
            # thumbnail (JPEG, 360 px wide)
            tw = THUMB_W
            th = max(1, round(h * tw / w))
            img.resize((tw, th), Image.LANCZOS).save(
                os.path.join(dirs['thumbs'], base + '.jpg'), 'JPEG',
                quality=THUMB_Q, optimize=True, progressive=True)
            # full-size (PNG, max 720 px wide)
            sw = min(SCREEN_W, w)
            sh = max(1, round(h * sw / w))
            img.resize((sw, sh), Image.LANCZOS).save(
                os.path.join(dirs['screens'], base + '.png'), 'PNG', optimize=True)
        print('%-18s icon + %d screenshots' % (slug, len(app['screenshots'])))

    for k, d in dirs.items():
        size = sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d))
        print('assets/%-8s %2d files, %.1f MB' % (k, len(os.listdir(d)), size / 1e6))
    return 0


if __name__ == '__main__':
    sys.exit(main())
