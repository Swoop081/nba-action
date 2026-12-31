import io
#!/usr/bin/env python3
"""Builds index.html and packs/ from src/ and artwork/."""
import base64, io, json, os
from PIL import Image, ImageDraw, ImageFont

os.chdir(os.path.dirname(os.path.abspath(__file__)))
read = lambda f: open(f, encoding='utf-8').read()
os.makedirs('packs', exist_ok=True)
logos = json.loads(read('src/logos.json'))
slug = lambda n: n.lower().replace(' ', '-')
def uri(im, q):
    b = io.BytesIO()
    im.save(b, 'WEBP', quality=q)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
HERO = {'2761654', '2761660', '2761474', '2761698'}  # full-art cards with no team badge in the corner
SIZE = 12                      # card pictures per pack file, loaded as needed
cards, packs = [], {}
for n, c in enumerate(json.loads(read('src/cards.json'))):
    im = Image.open(f"artwork/{c['id']}.webp").convert('RGBA')
    w, h = im.size
    packs.setdefault(n // SIZE, {})[c['id']] = uri(im.resize((300, round(h * 300 / w)), Image.LANCZOS), 68)
    cards.append(dict(n=c['name'], v=c['value'], pos=c['pos'], team=c['team'], s=c['set'], i=c['id'], p=n // SIZE))
    # teams without a supplied logo: cut the badge from the corner of one of their cards
    k = slug(c['team'])
    if k not in logos and c['set'] not in ('vice', 'season3') and c['id'] not in HERO:
        cut = im.crop((int(w * .805), int(h * .835), int(w * .955), int(h * .945))).resize((150, 150), Image.LANCZOS)
        logos[k] = uri(cut, 90)
for f in os.listdir('packs'):
    os.remove('packs/' + f)
for k, d in packs.items():
    open(f'packs/p{k}.js', 'w').write('Object.assign(IMG,' + json.dumps(d) + ');\n')
ICONS = dict(season='tis_the_season', vice='vice_city', parallel='parallel_universe', prime='prime_series_i_wilt_chamberlain',
             greatness='greatness_series_nba_is_back', fright='fright', ominous='ominous', backyard='backyard_ballers',
             season2='season_2', primetime='primetime',
             season1='season_1', season3='season_3', dunktober='dunktober', glow='glow_up', next='next_chapter', denied='denied',
             clash='class_clash', crown='take_the_crown', wheels='wheels_up', picture='picture_perfect', proven='proven',
             summer='summer_shine_past_and_present', showtime='showtime', amethyst='amethyst', diamond='diamond',
             pink='pink_diamond', opal='galaxy_opal', ultra='ultra_edition_preorder', welcome='welcome_to_myteam',
             starters='starters', players='players', base='27_nba_series_1_rewards', rewards='27_nba_series_1_rewards', wbase='27_wnba_series_1_rewards', wrewards='27_wnba_series_1_rewards')
own = []  # logos supplied as files are already the right shape
for slug in sorted(set(logos) | {c['team'].lower().replace(' ', '-') for c in cards}):
    f = f"artwork/icon_{slug.replace('-', '_').replace('la_clippers', 'los_angeles_clippers')}.webp"
    if os.path.exists(f):
        im = Image.open(f).convert('RGBA')
        im = im.crop(im.getbbox())
        im.thumbnail((200, 200), Image.LANCZOS)
        buf = io.BytesIO()
        im.quantize(128, method=Image.FASTOCTREE).save(buf, 'PNG', optimize=True)
        logos[slug] = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
        own.append(slug)
        print('team logo', slug)
sets = {}
for name, f in ICONS.items():
    im = Image.open(f'artwork/icon_{f}.webp').convert('RGBA')
    if name == 'prime':  # one set for all four headline players, so drop the name under the logo
        im = im.crop(im.getbbox())
        im = im.crop((0, 0, im.width, int(im.height * .76)))
    if name in ('base', 'wbase'):  # the base set is the rewards logo without the word REWARDS
        im = im.crop(im.getbbox())
        im = im.crop((0, 0, im.width, int(im.height * .79)))
    sets[name] = uri(im.crop(im.getbbox()), 90)
# no 2K HQ logo was supplied, so letter one
im = Image.new('RGBA', (300, 150))
d = ImageDraw.Draw(im)
d.text((150, 75), '2K HQ', font=ImageFont.load_default(92), anchor='mm', fill='white', stroke_width=6, stroke_fill='#c4122f')
sets['hq'] = uri(im.crop(im.getbbox()), 90)
page = (read('src/app.html').replace('<!--CSS-->', read('src/style.css.html'))
        .replace('/*FONTS*/', read('src/fonts.css'))
        .replace('/*CARDS*/', json.dumps(cards)).replace('/*LOGOS*/', json.dumps(logos)).replace('/*OWN*/', json.dumps(own))
        .replace('/*SETIMG*/', json.dumps(sets)))
open('index.html', 'w', encoding='utf-8').write(page)
print(len(cards), 'cards,', len(page) // 1024, 'KB,', len(packs), 'packs,',
      sum(os.path.getsize(f'packs/p{k}.js') for k in packs) // 1024, 'KB')
