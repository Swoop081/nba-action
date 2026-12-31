#!/usr/bin/env python3
"""Builds index.html (the whole game in one file) from src/ and cards/."""
import base64, io, json, os
from PIL import Image

os.chdir(os.path.dirname(os.path.abspath(__file__)))
read = lambda f: open(f, encoding='utf-8').read()
cards = []
for c in json.loads(read('src/cards.json')):
    im = Image.open(f"cards/{c['id']}.webp").convert('RGBA')
    im = im.resize((460, round(im.height * 460 / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, 'WEBP', quality=84)
    cards.append(dict(id=c['id'], n=c['name'], v=c['value'], pos=c['pos'], team=c['team'],
                      i='data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()))
page = (read('src/app.html').replace('<!--CSS-->', read('src/style.css.html'))
        .replace('/*FONTS*/', read('src/fonts.css')).replace('/*CARDS*/', json.dumps(cards)).replace('/*LOGOS*/', read('src/logos.json')))
open('index.html', 'w', encoding='utf-8').write(page)
print(len(cards), 'cards,', len(page) // 1024, 'KB')
