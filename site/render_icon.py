#!/usr/bin/env python3
"""Render an Android adaptive-icon vector drawable set to a 512x512 PNG.

Usage: render_icon.py <res_dir> <out.png>
Expects <res_dir>/drawable/ic_launcher_background.xml, ic_launcher_foreground.xml
(and mipmap-anydpi-v26/ic_launcher.xml for reference only).
Requires: rsvg-convert on PATH.
"""
import os, re, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
from PIL import Image

ANDROID = '{http://schemas.android.com/apk/res/android}'


def load_vector(path):
    """Return (vw, vh, [(fill, d), ...]) for a <vector> drawable."""
    root = ET.parse(path).getroot()
    vw = float(root.get(ANDROID + 'viewportWidth'))
    vh = float(root.get(ANDROID + 'viewportHeight'))
    paths = []
    for el in root.iter():
        tag = el.tag.split('}')[-1]
        if tag != 'path':
            continue
        d = el.get(ANDROID + 'pathData')
        if not d:
            continue
        fill = el.get(ANDROID + 'fillColor') or '#000000'
        if fill.startswith('@'):
            fill = '#000000'
        paths.append((fill, d))
    return vw, vh, paths


def load_background(path):
    """Return a gradient spec dict for a <shape> with a linear <gradient>."""
    root = ET.parse(path).getroot()
    grad = None
    for el in root.iter():
        if el.tag.split('}')[-1] == 'gradient':
            grad = el
    if grad is None:
        return None
    angle = float(grad.get(ANDROID + 'angle') or 0)
    start = grad.get(ANDROID + 'startColor') or '#000000'
    end = grad.get(ANDROID + 'endColor') or '#FFFFFF'
    import math
    # Android: 0 deg = left->right, 90 = bottom->top.
    rad = math.radians(angle)
    dx, dy = math.cos(rad), -math.sin(rad)
    x1 = 50 - dx * 50
    y1 = 50 - dy * 50
    x2 = 50 + dx * 50
    y2 = 50 + dy * 50
    return {'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2, 'start': start, 'end': end}


def build_svg(bg, vw, vh, paths, size):
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
        'viewBox="0 0 %g %g">' % (size, size, vw, vh)
    ]
    parts.append('<defs>')
    if bg:
        parts.append(
            '<linearGradient id="bg" gradientUnits="userSpaceOnUse" '
            'x1="%g%%" y1="%g%%" x2="%g%%" y2="%g%%">'
            '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/>'
            '</linearGradient>' % (bg['x1'], bg['y1'], bg['x2'], bg['y2'], bg['start'], bg['end'])
        )
    parts.append('</defs>')
    parts.append('<rect x="0" y="0" width="%g" height="%g" fill="%s"/>' % (
        vw, vh, 'url(#bg)' if bg else '#000000'))
    for fill, d in paths:
        parts.append('<path fill="%s" fill-rule="nonzero" d="%s"/>' % (fill, d))
    parts.append('</svg>')
    return '\n'.join(parts)


def main():
    res_dir, out = sys.argv[1], sys.argv[2]
    bg_xml = os.path.join(res_dir, 'drawable', 'ic_launcher_background.xml')
    fg_xml = os.path.join(res_dir, 'drawable', 'ic_launcher_foreground.xml')
    bg = load_background(bg_xml)
    vw, vh, paths = load_vector(fg_xml)
    # adaptive icon: whole 108dp layer, visible mask = central 72dp -> render 3x, crop centre 1/3
    full = 512 * 3 // 2  # 768
    svg = build_svg(bg, vw, vh, paths, full)
    with tempfile.TemporaryDirectory() as td:
        sp = os.path.join(td, 'icon.svg')
        pp = os.path.join(td, 'icon.png')
        with open(sp, 'w') as f:
            f.write(svg)
        subprocess.run(['rsvg-convert', '-w', str(full), '-h', str(full),
                        '-o', pp, sp], check=True)
        im = Image.open(pp).convert('RGBA')
    side = full * 2 // 3
    off = (full - side) // 2
    im = im.crop((off, off, off + side, off + side)).resize((512, 512), Image.LANCZOS)
    im.save(out, 'PNG', optimize=True)
    print('wrote', out, im.size)


if __name__ == '__main__':
    main()
