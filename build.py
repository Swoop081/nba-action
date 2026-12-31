#!/usr/bin/env python3
"""Builds index.html and packs/ from src/ and artwork/."""
import base64, io, json, os
from PIL import Image

os.chdir(os.path.dirname(os.path.abspath(__file__)))
read = lambda f: open(f, encoding='utf-8').read()
os.makedirs('packs', exist_ok=True)
logos = json.loads(read('src/logos.json'))
slug = lambda n: n.lower().replace(' ', '-')
def uri(im, q):
    b = io.BytesIO()
    im.save(b, 'WEBP', quality=q)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
HERO = {'2761654', '2761660'}  # full-art cards with no team badge in the corner
SIZE = 30                      # card pictures per pack file, loaded as needed
cards, packs = [], {}
for n, c in enumerate(json.loads(read('src/cards.json'))):
    im = Image.open(f"artwork/{c['id']}.webp").convert('RGBA')
    w, h = im.size
    packs.setdefault(n // SIZE, {})[c['id']] = uri(im.resize((330, round(h * 330 / w)), Image.LANCZOS), 70)
    cards.append(dict(n=c['name'], v=c['value'], pos=c['pos'], team=c['team'], s=c['set'], i=c['id'], p=n // SIZE))
    # teams without a supplied logo: cut the badge from the corner of one of their cards
    k = slug(c['team'])
    if k not in logos and c['set'] != 'vice' and c['id'] not in HERO:
        cut = im.crop((int(w * .805), int(h * .835), int(w * .955), int(h * .945))).resize((150, 150), Image.LANCZOS)
        logos[k] = uri(cut, 90)
for k, d in packs.items():
    open(f'packs/p{k}.js', 'w').write('Object.assign(IMG,' + json.dumps(d) + ');\n')
ICONS = dict(season='tis_the_season', vice='vice_city', parallel='parallel_universe', prime='prime_series_i_wilt_chamberlain',
             greatness='greatness_series_nba_is_back', fright='fright', ominous='ominous', backyard='backyard_ballers',
             season2='season_2', primetime='primetime')
sets = {}
for name, f in ICONS.items():
    im = Image.open(f'artwork/icon_{f}.webp').convert('RGBA')
    if name == 'prime':  # one set for all four headline players, so drop the name under the logo
        im = im.crop(im.getbbox())
        im = im.crop((0, 0, im.width, int(im.height * .76)))
    sets[name] = uri(im.crop(im.getbbox()), 90)
page = (read('src/app.html').replace('<!--CSS-->', read('src/style.css.html'))
        .replace('/*FONTS*/', read('src/fonts.css'))
        .replace('/*CARDS*/', json.dumps(cards)).replace('/*LOGOS*/', json.dumps(logos))
        .replace('/*SETIMG*/', json.dumps(sets)))
open('index.html', 'w', encoding='utf-8').write(page)
print(len(cards), 'cards,', len(page) // 1024, 'KB,', len(packs), 'packs,',
      sum(os.path.getsize(f'packs/p{k}.js') for k in packs) // 1024, 'KB')
