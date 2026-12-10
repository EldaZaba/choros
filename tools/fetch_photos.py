"""Stáhne fotky k poznávačce z Wikimedia Commons (náhledy 500 px), uloží je jako WebP
a zapíše autory a licence do foto/fotky.json. Spouští se v GitHub Actions."""
import html, io, json, os, re, time, urllib.parse, urllib.request
from PIL import Image, ImageDraw

UA = 'ChorosTrenink/1.0 (https://github.com/EldaZaba/choros; school quiz app, one-off photo fetch)'

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception:
            if attempt == 4:
                raise
            time.sleep(4 * (attempt + 1))

def api(host, params):
    q = {'action': 'query', 'format': 'json', 'formatversion': '2', 'maxlag': '5', **params}
    return json.loads(get(f'https://{host}/w/api.php?' + urllib.parse.urlencode(q)))

def txt(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h or ''))).strip()[:100]

sp = json.load(open('tools/species.json', encoding='utf-8'))
want = [s['latin'] for s in sp if not s.get('file')]
lead = {}
for k in range(0, len(want), 40):
    part = want[k:k + 40]
    q = api('en.wikipedia.org', {'prop': 'pageimages', 'piprop': 'name', 'redirects': '1', 'titles': '|'.join(part)})['query']
    nm = {x['from']: x['to'] for x in q.get('normalized', [])}
    rd = {x['from']: x['to'] for x in q.get('redirects', [])}
    pg = {p['title']: p for p in q.get('pages', [])}
    for t in part:
        t2 = nm.get(t, t); t2 = rd.get(t2, t2)
        p = pg.get(t2)
        if p and p.get('pageimage'):
            lead[t] = p['pageimage']
files = {s['latin']: (s.get('file') or lead.get(s['latin'])) for s in sp}
# u druhů s nápovědou 'q' zkusíme na Commons najít názornější detail (listy, šišky, květ)
for s in sp:
    if s.get('q') and not s.get('file'):
        try:
            r = api('commons.wikimedia.org', {'list': 'search', 'srnamespace': '6', 'srlimit': '5',
                                             'srsearch': s['q'] + ' filetype:bitmap -drawing -illustration -herbarium'})
            hits = [h['title'][5:] for h in r['query'].get('search', []) if h['title'].lower().endswith(('.jpg', '.jpeg'))]
            if hits:
                files[s['latin']] = hits[0].replace(' ', '_')
        except Exception as e:
            print('search failed', s['latin'], e)

meta = {}
names = sorted({f for f in files.values() if f})
for k in range(0, len(names), 40):
    q = api('commons.wikimedia.org', {'prop': 'imageinfo', 'iiprop': 'url|extmetadata', 'iiurlwidth': '500',
                                     'iiextmetadatafilter': 'Artist|LicenseShortName|LicenseUrl',
                                     'titles': '|'.join('File:' + f for f in names[k:k + 40])})['query']
    for p in q.get('pages', []):
        ii = (p.get('imageinfo') or [None])[0]
        if ii:
            meta[p['title'][5:].replace(' ', '_')] = ii

os.makedirs('foto', exist_ok=True)
out, thumbs = [], []
for s in sp:
    f = files.get(s['latin'])
    m = meta.get((f or '').replace(' ', '_'))
    rec = {'i': s['i'], 'c': s['c'], 'n': s['n'], 'latin': s['latin'], 'file': f, 'ok': False}
    if m and m.get('thumburl'):
        try:
            im = Image.open(io.BytesIO(get(m['thumburl']))).convert('RGB')
            if im.width > 480:
                im = im.resize((480, round(im.height * 480 / im.width)), Image.LANCZOS)
            slug = re.sub(r'[^a-z0-9]+', '-', s['latin'].lower()).strip('-')
            im.save(f'foto/{slug}.webp', 'WEBP', quality=72, method=6)
            em = m.get('extmetadata', {})
            rec.update(ok=True, src=f'foto/{slug}.webp', w=im.width, h=im.height,
                       a=txt(em.get('Artist', {}).get('value')), l=txt(em.get('LicenseShortName', {}).get('value')),
                       lu=em.get('LicenseUrl', {}).get('value', ''),
                       page='https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(f.replace(' ', '_')))
            t = im.copy(); t.thumbnail((240, 180)); thumbs.append((t, f"{s['i']} {s['n']}"))
        except Exception as e:
            rec['err'] = str(e)[:200]
    else:
        rec['err'] = 'no commons file'
    out.append(rec)
    time.sleep(0.4)

json.dump(out, open('foto/fotky.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
cols = 8
sheet = Image.new('RGB', (cols * 250, ((len(thumbs) + cols - 1) // cols) * 210), 'white')
d = ImageDraw.Draw(sheet)
for k, (t, label) in enumerate(thumbs):
    x, y = (k % cols) * 250, (k // cols) * 210
    sheet.paste(t, (x + 5, y + 5)); d.text((x + 5, y + 190), label, fill='black')
sheet.save('tools/nahled.jpg', quality=80)
print(sum(r['ok'] for r in out), '/', len(out), 'photos')
for r in out:
    if not r['ok']:
        print('MISSING', r['i'], r['n'], r['latin'], r.get('err'))
