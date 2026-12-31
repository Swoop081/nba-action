#!/usr/bin/env python3
"""Builds index.html and img/ from src/ and artwork/."""
import base64, io, json, os
from PIL import Image

os.chdir(os.path.dirname(os.path.abspath(__file__)))
read = lambda f: open(f, encoding='utf-8').read()
os.makedirs('img', exist_ok=True)
logos = json.loads(read('src/logos.json'))
slug = lambda n: n.lower().replace(' ', '-')
cards = []
for c in json.loads(read('src/cards.json')):
    out = f"img/{c['id']}.webp"
    if not os.path.exists(out):
        im = Image.open(f"artwork/{c['id']}.webp").convert('RGBA')
        im.resize((420, round(im.height * 420 / im.width)), Image.LANCZOS).save(out, 'WEBP', quality=82)
    cards.append(dict(n=c['name'], v=c['value'], pos=c['pos'], team=c['team'], s=c['set'], i=out))
    # teams without a supplied logo: cut the badge from the corner of one of their cards
    k = slug(c['team'])
    if k not in logos and c['set'] != 'vice':
        im = Image.open(f"artwork/{c['id']}.webp").convert('RGBA')
        w, h = im.size
        cut = im.crop((int(w * .805), int(h * .835), int(w * .955), int(h * .945))).resize((150, 150), Image.LANCZOS)
        b = io.BytesIO()
        cut.save(b, 'WEBP', quality=90)
        logos[k] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
for name, f in (('season', 'tis_the_season'), ('vice', 'vice_city'), ('parallel', 'parallel_universe'), ('prime', 'prime_series_i_wilt_chamberlain')):
    Image.open(f'artwork/icon_{f}.webp').save(f'img/set_{name}.webp', 'WEBP', quality=90)
page = (read('src/app.html').replace('<!--CSS-->', read('src/style.css.html'))
        .replace('/*FONTS*/', read('src/fonts.css'))
        .replace('/*CARDS*/', json.dumps(cards)).replace('/*LOGOS*/', json.dumps(logos)))
open('index.html', 'w', encoding='utf-8').write(page)
print(len(cards), 'cards,', len(page) // 1024, 'KB')

# single.html: the same game with every picture inside the one file
uri = lambda p: 'data:image/webp;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
one = page
for c in cards:
    one = one.replace(json.dumps(c['i']), json.dumps(uri(c['i'])))
sets = json.dumps({k: uri(f'img/set_{k}.webp') for k in ('season', 'vice', 'parallel', 'prime')})
one = one.replace('const setLogo=k=>`img/set_${k}.webp`;', 'const SETIMG=' + sets + ';const setLogo=k=>SETIMG[k];')
assert '"img/' not in one and '`img/' not in one
open('single.html', 'w', encoding='utf-8').write(one)
print('single.html', len(one) // 1024, 'KB')
