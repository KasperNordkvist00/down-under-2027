#!/usr/bin/env python3
"""Lägg till ett inlägg (och/eller uppdatera var vi är) på Följ oss-sidan.

Exempel:
  python3 tools/add_post.py --place "Cairns" --country Australien --title "Framme!" \
      --text "Varmt och skönt." bild1.jpg bild2.jpg
  python3 tools/add_post.py --place "Noosa" --country Australien --now-only

Plats: --ll lat,lon, annars GPS i första bildens EXIF, annars planens stopp med samma namn.
Datum: --date ÅÅÅÅ-MM-DD, annars bildens EXIF-datum, annars i dag.
Bilderna roteras rätt, skalas ner till max 1800 px och sparas utan EXIF (ingen exakt GPS publiceras).
Positionen avrundas till två decimaler (ungefär stadsdelsnivå).
"""
import argparse, json, re, sys, datetime, pathlib, unicodedata
from PIL import Image, ImageOps, ExifTags

ROOT = pathlib.Path(__file__).resolve().parent.parent
J = ROOT / 'journal.json'
PH = ROOT / 'photos'

def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40] or 'plats'

def exif_info(path):
    try:
        im = Image.open(path); ex = im.getexif()
    except Exception:
        return None, None
    date = None
    sub = ex.get_ifd(0x8769) if hasattr(ex, 'get_ifd') else {}
    raw = sub.get(36867) or ex.get(306)
    if raw:
        m = re.match(r'(\d{4}):(\d\d):(\d\d)', str(raw))
        if m: date = '-'.join(m.groups())
    ll = None
    try:
        g = ex.get_ifd(0x8825)
        if g and 2 in g and 4 in g:
            f = lambda v: float(v[0]) + float(v[1]) / 60 + float(v[2]) / 3600
            lat, lon = f(g[2]), f(g[4])
            if g.get(1) == 'S': lat = -lat
            if g.get(3) == 'W': lon = -lon
            ll = [round(lat, 2), round(lon, 2)]
    except Exception:
        pass
    return date, ll

def main():
    a = argparse.ArgumentParser()
    a.add_argument('photos', nargs='*')
    a.add_argument('--place', required=True); a.add_argument('--country', default='')
    a.add_argument('--ll'); a.add_argument('--date'); a.add_argument('--title', default=''); a.add_argument('--text', default='')
    a.add_argument('--caps', default='', help='bildtexter separerade med |')
    a.add_argument('--now-only', action='store_true', help='uppdatera bara var vi är, inget inlägg')
    a.add_argument('--not-now', action='store_true', help='flytta inte "just nu"-positionen')
    o = a.parse_args()
    j = json.loads(J.read_text())
    edate, ell = (exif_info(o.photos[0]) if o.photos else (None, None))
    ll = [round(float(x), 2) for x in o.ll.split(',')] if o.ll else ell
    if not ll:
        for s in j.get('plan', []):
            if s['name'].lower().startswith(o.place.lower()) or o.place.lower() in s['name'].lower():
                ll = s['ll']; break
    if not ll: sys.exit('Hittar ingen position – ange --ll lat,lon')
    date = o.date or edate or datetime.date.today().isoformat()
    if not o.not_now:
        j['now'] = {'place': o.place, 'country': o.country, 'll': ll, 'since': date}
    if not o.now_only:
        PH.mkdir(exist_ok=True)
        caps = o.caps.split('|') if o.caps else []
        post = next((p for p in j['posts'] if p['date'] == date and p['place'] == o.place), None)
        if not post:
            post = {'date': date, 'place': o.place, 'country': o.country, 'll': ll, 'title': o.title, 'text': o.text, 'photos': []}
            j['posts'].append(post)
        else:
            if o.title: post['title'] = o.title
            if o.text: post['text'] = (post['text'] + '\n\n' + o.text).strip()
        for i, src in enumerate(o.photos):
            im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
            im.thumbnail((1800, 1800))
            n = len(post['photos']) + 1
            name = f'{date}-{slug(o.place)}-{n}.jpg'
            while (PH / name).exists():
                n += 1; name = f'{date}-{slug(o.place)}-{n}.jpg'
            im.save(PH / name, 'JPEG', quality=82, optimize=True, progressive=True)
            post['photos'].append({'src': f'photos/{name}', 'w': im.width, 'h': im.height, 'cap': caps[i].strip() if i < len(caps) else ''})
        j['posts'].sort(key=lambda p: p['date'])
    j['updated'] = datetime.date.today().isoformat()
    J.write_text(json.dumps(j, ensure_ascii=False, separators=(',', ':')))
    print('OK', date, o.place, ll, f"{len(o.photos)} bilder")

if __name__ == '__main__':
    main()
