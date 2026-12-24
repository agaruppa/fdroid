#!/usr/bin/env python3
"""Создаёт миниатюры скриншотов для верхней страницы сайта репозитория.

Запуск из каталога сайта:  python3 make-thumbs.py
Полные скриншоты остаются в repo/<package>/en-US/phoneScreenshots/.
"""
import os
from PIL import Image

SITE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SITE, "assets", "thumbs")
TARGET_H = 640
# Широкие изображения (напр. обрезанный виджет SysLine 1080x138) масштабируем
# не по высоте, а по ширине, иначе миниатюра выходит в тысячи пикселей.
MAX_W = 1000

SOURCES = {
    "minislauncher": "io.github.agaruppa.minislauncher",
    "mynews": "com.agaruppa.mynews",
    "sysline": "com.minis.sysline",
}

os.makedirs(OUT, exist_ok=True)
n = 0
for slug, pkg in SOURCES.items():
    d = os.path.join(SITE, "repo", pkg, "en-US", "phoneScreenshots")
    if not os.path.isdir(d):
        print("skip (no dir):", d)
        continue
    for f in sorted(os.listdir(d)):
        if not f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            continue
        src = os.path.join(d, f)
        im = Image.open(src).convert("RGB")
        w = max(1, round(im.width * TARGET_H / im.height))
        if w > MAX_W:
            h = max(1, round(im.height * MAX_W / im.width))
            im = im.resize((MAX_W, h), Image.LANCZOS)
        else:
            im = im.resize((w, TARGET_H), Image.LANCZOS)
        name = "%s-%s.jpg" % (slug, os.path.splitext(f)[0])
        im.save(os.path.join(OUT, name), "JPEG", quality=82, optimize=True, progressive=True)
        print("thumb", name, im.size, os.path.getsize(os.path.join(OUT, name)))
        n += 1
print("total", n)
