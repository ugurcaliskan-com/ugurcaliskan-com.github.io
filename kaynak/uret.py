"""Siteyi üretir: python3 kaynak/uret.py
Yeni yazı: icerik/yazilar/kisa-adres.md (üstte 'anahtar: değer' satırları, sonra ---, sonra metin).
Not: depo herkese açık, bitmemiş yazı ve özel bilgi buraya konmaz."""
import json, hashlib, shutil, sys, datetime as dt
from html import escape
from pathlib import Path
import markdown
from jinja2 import Environment
from markupsafe import Markup
K = Path(__file__).parent
CIKTI = Path(sys.argv[1]) if len(sys.argv) > 1 else K.parent
AYLAR = 'Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık'.split()
ayar = json.loads((K/'ayar.json').read_text())
if len(sys.argv) > 2: ayar.update(json.loads(sys.argv[2]))
ort = Environment(autoescape=True)
sablon = ort.from_string((K/'sablon.html').read_text())
A = ayar['adres']
ozel_cv = Path(ayar.get('cv_dosyasi') or K/'icerik/ozgecmis.html')
cv_var = ayar['ozgecmis_yayinda']
menu = [('Yazılar', '/yazilar/'), ('Hakkımda', '/hakkimda/')] + ([('Özgeçmiş', '/ozgecmis/')] if cv_var else [])
surum = hashlib.md5((K.parent/'assets/site.css').read_bytes() + (K.parent/'assets/site.js').read_bytes() + (K.parent/'assets/koli.js').read_bytes()).hexdigest()[:8]
yollar = []
kisi = {'@type': 'Person', '@id': A + '/#ugur', 'name': 'Uğur Çalışkan', 'url': A + '/', 'jobTitle': 'Gıda Mühendisi',
        'image': A + '/assets/img/ugur-caliskan.jpg', 'email': 'mailto:iletisim@ugurcaliskan.com',
        'alumniOf': {'@type': 'CollegeOrUniversity', 'name': 'Tekirdağ Namık Kemal Üniversitesi'},
        'knowsAbout': ['Gıda mühendisliği', 'Ar-Ge', 'Sürekli iyileştirme', 'Yalın üretim', 'Veri analizi'],
        'sameAs': ['https://www.linkedin.com/in/caliskan-ugur/']}

def gun(t, yil=False):
    return f'{t.day} {AYLAR[t.month-1]}' + (f' {t.year}' if yil else '')

def md(metin):
    return markdown.markdown(ort.from_string(metin).render(ayar=ayar), extensions=['tables', 'smarty', 'attr_list', 'md_in_html'],
        extension_configs={'smarty': {'smart_quotes': False, 'smart_dashes': False}})

def yaz(yol, baslik, ozet, govde, veri=None, tarih=None, **ek):
    if veri: veri = Markup(json.dumps({'@context': 'https://schema.org', **veri}, ensure_ascii=False).replace('</', '<\\/'))
    h = sablon.render(ayar=ayar, yol=yol, baslik=baslik, ozet=ozet, govde=Markup(govde), veri=veri, menu=menu, surum=surum,
                      yil=max(2027, dt.date.today().year), **{k: Markup(v) if k == 'ust_ek' else v for k, v in ek.items()})
    d = CIKTI/yol.lstrip('/')
    if not yol.endswith('.html'):
        d = d/'index.html'
        if yol != '/gizlilik/': yollar.append((yol, tarih))
    d.parent.mkdir(parents=True, exist_ok=True); d.write_text(h)

# yazılar
yazilar = []
for f in (K/'icerik/yazilar').glob('*.md'):
    ust, metin = f.read_text().split('\n---\n', 1)
    y = dict(s.split(': ', 1) for s in ust.strip().splitlines())
    y.update(yol=f'/yazilar/{f.stem}/', t=dt.date.fromisoformat(y['tarih']), metin=md(metin))
    yazilar.append(y)
yazilar.sort(key=lambda y: y['t'], reverse=True)
sinif = {'Veri analizi': 'k-veri', 'Sahadan': 'k-saha', 'Küçük araçlar': 'k-arac'}
def koli(y, seviye='h3'):
    b = escape(y['baslik'], False)
    if 'yol' in y: b = f'<a href="{y["yol"]}">{b}</a>'
    t = y.get('t') or dt.date.fromisoformat(y['tarih'])
    not_ = f'<p class="not">{escape(y["not"], False)}</p>' if y.get('not') else ''
    return (f'<article class="koli"><i class="kapak"></i><i class="kapak sag"></i>{not_}<div class="kutu"><div class="kagit"><p class="{sinif[y["tur"]]}"><span>{y["tur"]}</span><time datetime="{t}">{gun(t)}</time></p>'
            f'<{seviye}>{b}</{seviye}><p>{escape(y["ozet"], False)}</p></div></div></article>')
yayinda = {y['baslik'] for y in yazilar}
sirada = [s for s in json.loads((K/'icerik/siradaki.json').read_text()) if s['baslik'] not in yayinda]
def koliler(l): return '<div class="koliler">' + ''.join(koli(y) for y in l) + '</div>'

def konus(y):
    return f'<p class="konus"><a href="{escape(y["linkedin"])}">Bu yazıyı LinkedIn’de konuşalım</a></p>' if y.get('linkedin') else ''

# ana sayfa
muhur = ''
if not yazilar and sirada:
    t = dt.date.fromisoformat(sirada[0]['tarih'])
    muhur = f'<p class="muhur" style="margin:0"><span>İlk yazı</span><b>{t.day}</b><span>{AYLAR[t.month-1]}</span></p>'
ust = (K/'icerik/ust.html').read_text().replace('{{ muhur }}', muhur)
ana = (K/'icerik/ana.html').read_text().replace('{{ koliler }}', koliler((yazilar + sirada)[:3]))
ana = ana.replace('{{ cv_bag }}', '<a href="/ozgecmis/">Özgeçmişimi gör</a>' if cv_var else '')
yaz('/', 'Uğur Çalışkan | Gıda mühendisi, Ar-Ge ve sürekli iyileştirme',
    'Gıda mühendisi Uğur Çalışkan’ın sitesi. Açık veriyle gıda analizleri, fabrikadan hikâyeler ve işi kolaylaştıran küçük araçlar.', ana,
    {'@graph': [{'@type': 'WebSite', 'name': 'Uğur Çalışkan', 'alternateName': 'ugurcaliskan.com', 'url': A + '/', 'inLanguage': 'tr'}, kisi]}, ust_ek=ust)

# hakkımda
h = md((K/'icerik/hakkimda.md').read_text()).replace('iletisim@ugurcaliskan.com', '<a href="mailto:iletisim@ugurcaliskan.com">iletisim@ugurcaliskan.com</a>')
KARELER = [('apple-pie-2022', 'İlk apple pie, 2022', 'Uğur Çalışkan maske ve önlükle büyük bir kasede hamur yoğuruyor, yanında soyulmuş elmalar var'),
    ('tarla-2023', 'Ürünün geldiği yer, 2023', 'Uğur Çalışkan biçilmiş buğday tarlasında kollarını iki yana açmış'),
    ('elma-2024', 'Girdi kalite kontrol, 2024', 'Uğur Çalışkan bonesiyle yeni gelen elmadan ısırık alıyor')]
kareler = '<section class="ic kareler-bolum"><h2 class="basl">Arşivden</h2><div class="kareler">' + ''.join(
    f'<figure class="foto"><img src="/assets/img/kare-{d}.jpg" srcset="/assets/img/kare-{d}.webp 480w, /assets/img/kare-{d}.jpg 800w" sizes="(max-width:600px) 42vw, 250px" width="800" height="880" loading="lazy" alt="{a}"><figcaption>{y}</figcaption></figure>' for d, y, a in KARELER) + '</div></section>'
yaz('/hakkimda/', 'Hakkımda | Uğur Çalışkan', 'Beyaz eşyadan konserveye, çikolatadan baklagile: gıda mühendisi Uğur Çalışkan kimdir, ne yazar, neyi merak eder?',
    f'<div class="ic sayfa iki"><div class="metin">{h}</div><figure class="foto"><img src="/assets/img/ugur-caliskan-mikroskop.jpg" srcset="/assets/img/ugur-caliskan-mikroskop-480.webp 480w, /assets/img/ugur-caliskan-mikroskop.webp 900w" sizes="288px" width="900" height="900" alt="Uğur Çalışkan beyaz önlükle üniversite laboratuvarında mikroskoba bakıyor"><figcaption>Üniversite laboratuvarı, 2022</figcaption></figure></div>' + kareler,
    {'@type': 'ProfilePage', 'url': A + '/hakkimda/', 'mainEntity': kisi})

# özgeçmiş
if cv_var:
    yaz('/ozgecmis/', 'Özgeçmiş | Uğur Çalışkan, gıda mühendisi', 'Uğur Çalışkan’ın özgeçmişi: Ar-Ge, sürekli iyileştirme ve kalite alanında gıda ve beyaz eşya deneyimi, eğitim, sertifikalar.',
        '<div class="ic sayfa"><div class="cv">' + ozel_cv.read_text() + '</div></div>', {'@type': 'ProfilePage', 'url': A + '/ozgecmis/', 'mainEntity': kisi})
else: shutil.rmtree(CIKTI/'ozgecmis', ignore_errors=True)

# yazı listesi ve yazılar
g = '<h1>Yazılar</h1>'
if yazilar: g += koliler(yazilar)
if sirada: g += ('<h2 class="basl" style="margin-top:64px">Sırada</h2>' if yazilar else '<p class="metin">İlk koli 19 Ocak’ta banttan iniyor. Sırada bunlar var:</p>') + koliler(sirada)
yaz('/yazilar/', 'Yazılar | Uğur Çalışkan', 'Açık veriyle gıda analizleri, fabrikadan hikâyeler ve küçük araçlar üzerine yazılar.', f'<div class="ic sayfa">{g}</div>')
for y in yazilar:
    yaz(y['yol'], f"{y['baslik']} | Uğur Çalışkan", y['ozet'],
        f'<article class="ic sayfa"><p class="tarih">{y["tur"]} · <time datetime="{y["t"]}">{gun(y["t"], True)}</time></p><h1>{escape(y["baslik"], False)}</h1><div class="metin">{y["metin"]}{konus(y)}</div></article>',
        {'@type': 'BlogPosting', 'headline': y['baslik'], 'description': y['ozet'], 'datePublished': y['tarih'], 'inLanguage': 'tr', 'mainEntityOfPage': A + y['yol'],
         'image': A + y.get('gorsel', '/assets/img/paylasim.png'), 'author': kisi}, tarih=y['tarih'], yazi=True, gorsel=y.get('gorsel'))

yaz('/gizlilik/', 'Gizlilik | Uğur Çalışkan', 'Bu sitede hangi verinin toplandığı ve çerez tercihi.', f'<div class="ic sayfa"><div class="metin">{md((K/"icerik/gizlilik.md").read_text())}</div></div>')
yaz('/404.html', 'Sayfa bulunamadı | Uğur Çalışkan', 'Aradığın sayfa burada yok.',
    '<div class="ic sayfa"><h1>Bu koli banttan düşmüş</h1><div class="metin"><p>Aradığın sayfa burada yok, belki de adresi değişti.</p><p><a class="dugme" href="/">Ana sayfaya dön</a></p></div></div>')

# arama motoru ve akış
(CIKTI/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
    f'<url><loc>{A}{y}</loc>' + (f'<lastmod>{t}</lastmod>' if t else '') + '</url>\n' for y, t in yollar) + '</urlset>\n')
(CIKTI/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {A}/sitemap.xml\n')
son = yazilar[0]['tarih'] if yazilar else '2027-01-01'
(CIKTI/'akis.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="tr"><title>Uğur Çalışkan</title><id>{A}/</id><link href="{A}/"/><link rel="self" href="{A}/akis.xml"/><updated>{son}T09:00:00+03:00</updated><author><name>Uğur Çalışkan</name></author>' + ''.join(
    f'<entry><title>{escape(y["baslik"])}</title><id>{A}{y["yol"]}</id><link href="{A}{y["yol"]}"/><updated>{y["tarih"]}T09:00:00+03:00</updated><summary>{escape(y["ozet"])}</summary></entry>' for y in yazilar) + '</feed>\n')
(CIKTI/'.nojekyll').touch()
print('tamam:', [y for y, _ in yollar])
