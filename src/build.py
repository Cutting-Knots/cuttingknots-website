#!/usr/bin/env python3
"""Cutting Knots site generator.

Run from the repository root:  python3 src/build.py
Writes every page (Italian and English) into the repository root, plus
site.css / site.js (copied with a content hash), sitemap.xml and llms.txt.
The village pages (villaggio.html, village.html), game.css and ck.js are not touched.
"""
import hashlib, html, json, os, re, shutil
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src')
SITE = 'https://www.cuttingknots.com'
EMAIL = 'info@cuttingknots.com'
LINKEDIN = 'https://www.linkedin.com/company/cutting-knots'
LASTMOD = '2026-12-20'
KN = json.load(open(os.path.join(SRC, 'knot.json')))
LOGO = open(os.path.join(SRC, 'logo.svg')).read()

# page key -> (Italian path, English path)
URL = {
    'home': ('/', '/en'),
    'enterprise': ('/enterprise', '/en/enterprise'),
    'academy': ('/ai-academy', '/en/ai-academy'),
    'small': ('/essentials', '/en/essentials'),
    'lavori': ('/lavori', '/en/work'),
    'software': ('/richiedi-software', '/en/request-software'),
    'svc-software': ('/enterprise/sviluppo-software', '/en/enterprise/software-development'),
    'svc-ai': ('/enterprise/ai-automazione', '/en/enterprise/ai-automation'),
    'svc-integrazione': ('/enterprise/integrazione-sistemi', '/en/enterprise/system-integration'),
    'svc-consulenza': ('/enterprise/consulenza', '/en/enterprise/consulting'),
    'chi': ('/chi-siamo', '/en/about'),
    'privacy': ('/privacy', '/en/privacy'),
    'contatti': ('/contatti', '/en/contact'),
    'villaggio': ('/villaggio', '/en/village'),
}
L = 'it'
def T(it, en): return it if L == 'it' else en
def u(key, lang=None): return URL[key][0 if (lang or L) == 'it' else 1]
def esc(s): return html.escape(s, quote=True)
def mailto(subject): return f'mailto:{EMAIL}?subject={quote(subject)}'
def hsh(path): return hashlib.sha1(open(path, 'rb').read()).hexdigest()[:8]

ARROW = '<svg aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
PLUS = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>'
SUN = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
MARK = f'<svg class="mark" aria-hidden="true" viewBox="0 0 310 260"><path class="k" d="{KN["REST"]}{KN["MID"]}"/><path class="c" d="{KN["CUT"]}"/></svg>'

# ------------------------------------------------------------------ images
def modern_images():
    """Writes an AVIF and a WebP copy next to every JPEG in img/ and video/ when missing or older than the JPEG."""
    from PIL import Image
    for d in ('img', 'video'):
        for f in sorted(os.listdir(os.path.join(ROOT, d))):
            if not f.endswith('.jpg'):
                continue
            src = os.path.join(ROOT, d, f)
            for ext, opts in (('.avif', dict(quality=55, speed=6)), ('.webp', dict(quality=80, method=6))):
                out = src[:-4] + ext
                if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src):
                    Image.open(src).convert('RGB').save(out, **opts)

def picture(src, alt, width, height, attrs='', srcset=None, sizes=None):
    """A JPEG with AVIF and WebP alternatives. srcset: list of (path, width) for responsive sizes."""
    def ss(ext):
        if not srcset:
            return src[:-4] + ext
        return ', '.join(f'{p[:-4] + ext} {w}w' for p, w in srcset)
    sz = f' sizes="{sizes}"' if sizes else ''
    jpg = f' srcset="{ss(".jpg")}"' if srcset else ''
    return (f'<picture><source type="image/avif" srcset="{ss(".avif")}"{sz}><source type="image/webp" srcset="{ss(".webp")}"{sz}>'
            f'<img src="{src}"{jpg}{sz} alt="{alt}" width="{width}" height="{height}"{attrs}></picture>')

# ------------------------------------------------------------------ shared data
# Products and projects live in content/lavori/<id>.json (one file each, Italian and English side by side):
# see content/lavori/README.md for the fields. They feed the Lavori page, one detail page each, the product cards
# on the home and Enterprise pages, the contact topics and llms.txt.
WORKS_DIR = os.path.join(ROOT, 'content', 'lavori')
# type -> (label, plural label), Italian and English
TYPES = {'prodotto': (('Prodotto', 'Product'), ('Prodotti', 'Products')),
         'cliente': (('Progetto cliente', 'Client project'), ('Progetti cliente', 'Client projects')),
         'team': (('Esperienza del team', 'Team experience'), ('Esperienze del team', 'Team experience'))}
SLUG = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
_WORKS = []

def load_works():
    """Reads and checks every work file once: a mistake stops the build with the file's name and the field."""
    out, seen = [], set()
    for f in sorted(os.listdir(WORKS_DIR)):
        if not f.endswith('.json'):
            continue
        path = os.path.join(WORKS_DIR, f)
        try:
            w = json.load(open(path, encoding='utf-8'))
        except ValueError as e:
            raise SystemExit(f'{path}: not valid JSON ({e})')
        def need(cond, msg):
            if not cond:
                raise SystemExit(f'{path}: {msg}')
        need(w.get('id') == f[:-5], '"id" must match the file name')
        need(SLUG.match(w['id']), '"id" may only hold lowercase letters, digits and dashes')
        need(w['id'] not in seen, 'duplicate id')
        need(w.get('type') in TYPES, f'"type" must be one of {", ".join(TYPES)}')
        for k in ('title', 'summary'):
            v = w.get(k)
            need(isinstance(v, str) and v or isinstance(v, dict) and v.get('it') and v.get('en'), f'"{k}" needs Italian and English text')
        need(isinstance(w.get('media'), dict), '"media" is missing')
        need(w['type'] != 'prodotto' or w.get('status') in (1, 2, 3, 4), 'a product needs "status" from 1 to 4')
        need(w.get('visibility', 'pubblico') in ('pubblico', 'anonimo', 'riservato'), '"visibility" must be pubblico, anonimo or riservato')
        need(all(x in ('software', 'ai', 'integrazione', 'consulenza') for x in w.get('services', [])), '"services" may hold software, ai, integrazione, consulenza')
        m = w['media']
        for k in ('poster', 'video'):
            if m.get(k):
                need(os.path.exists(os.path.join(ROOT, m[k].lstrip('/'))), f'media.{k} {m[k]} does not exist')
        seen.add(w['id'])
        if not w.get('draft'):
            out.append(w)
    return sorted(out, key=lambda w: (w.get('order', 1000), w['id']))

def lt(v):
    """Localised text: a plain string is the same in both languages."""
    if v is None or isinstance(v, (str, int, float)):
        return v
    return v.get(L) or v.get('it')

def works(kind=None):
    return [w for w in _WORKS if kind is None or w['type'] == kind]

def work_path(w, lang=None):
    return f"{u('lavori', lang)}/{w['id']}"

def type_label(w, plural=False):
    return T(*TYPES[w['type']][1 if plural else 0])

def products():
    """The products, in the shape the contact page and llms.txt use."""
    return [dict(id=w['id'], name=lt(w['title']), stage=w['status'], short=lt(w['summary']),
                 subj=lt(w.get('cta', {}).get('subject')) or f"{lt(w['title'])} – {T('richiesta informazioni', 'information request')}")
            for w in works('prodotto')]

def xp_link(id):
    w = next(w for w in _WORKS if w['id'] == id)
    return f'<a href="{work_path(w)}">{esc(lt(w["title"]))}</a>'

PLAY = '<svg aria-hidden="true" width="12" height="12" viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15l13-7.5z"/></svg>'

def work_media(w, big=False):
    """The picture of a work: poster image (+ video), the ORION drawing, or a big figure for projects without images."""
    m = w['media']
    fit = ' contain' if m.get('fit') == 'contain' else ''
    if m.get('art') == 'orion':
        inner = ORION_ART.format(alt=esc(lt(m.get('alt')) or lt(w['title'])))
        cls = ' art'
    elif m.get('poster'):
        alt = esc(lt(m.get('alt')) or '')
        inner = picture(m['poster'], alt, m.get('width', 1280), m.get('height', 720), ' loading="lazy"')
        if m.get('video'):
            if big:  # detail page: the whole clip with controls; JS starts it unless reduced motion is on
                inner = (f'<video src="{m["video"]}" poster="{m["poster"]}" muted loop playsinline controls preload="metadata" data-autoplay '
                         f'aria-label="{esc(T("Video: ", "Video: ") + (lt(m.get("alt")) or lt(w["title"])))}"></video>')
            else:  # card: a silent preview loaded on first hover, decorative (the card's text says it all)
                inner += f'<video data-src="{m["video"]}" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video><span class="wk-play" aria-hidden="true">{PLAY}</span>'
        cls = fit
    else:
        mt = m.get('metric') or {}
        inner = f'<div class="wk-fig"><b>{esc(lt(mt.get("value")) or lt(w["title"]))}</b><span>{esc(lt(mt.get("label")) or "")}</span></div>{MARK}'
        cls = ' metric'
    cap = f'<figcaption>{esc(lt(m["caption"]))}</figcaption>' if big and m.get('caption') else ''
    return f'<figure class="wk-m{cls}">{inner}{cap}</figure>'

def status_badge(w):
    st = stages()[w['status'] - 1][0]
    cls = {3: 'pilot', 2: 'proto', 4: 'live'}.get(w['status'], '')
    return f'<span class="st {cls}"><i></i>{st}</span>'

def work_card(w, heading='h3'):
    tags = lt(w.get('tags')) or []
    chips = f'<span class="wk-type t-{w["type"]}">{type_label(w)}</span>' + ''.join(f'<span>{esc(t)}</span>' for t in tags)
    linked = w.get('visibility') != 'riservato'
    tagname = 'a' if linked else 'div'
    href = f' href="{work_path(w)}"' if linked else ''
    return f'''<li class="wk" id="{w['id']}" data-type="{w['type']}" data-tags="{esc('|'.join(tags))}" data-services="{'|'.join(w.get('services', []))}"><{tagname} class="wk-a"{href}>
  {work_media(w)}
  <div class="wk-b"><p class="wk-tags">{chips}</p><{heading}>{esc(lt(w['title']))}</{heading}><p>{esc(lt(w['summary']))}</p>
  <div class="wk-foot">{status_badge(w) if w['type'] == 'prodotto' else ''}{f'<span class="more">{T("Scopri", "Explore")} {ARROW}</span>' if linked else f'<span class="wk-conf">{T("Dettagli riservati", "Details confidential")}</span>'}</div></div></{tagname}></li>'''

def work_cards(items, heading='h3'):
    return '<ul class="wks">' + ''.join(work_card(w, heading) for w in items) + '</ul>'

def stages():
    return [(T('In sviluppo', 'In development'), T('Lo stiamo costruendo: non si può ancora provare.', "We are building it: it can't be tried yet.")),
            (T('Prototipo', 'Prototype'), T('Esiste una versione dimostrativa; la prova in un contesto reale è ancora da fare.', 'A demo version exists; trying it in a real setting is still to come.')),
            (T('Pilota', 'Pilot'), T('Lo stiamo provando su casi reali, prima del rilascio.', 'We are trying it on real cases, before release.')),
            (T('In uso', 'In use'), T('Disponibile e in uso.', 'Available and in use.'))]

# ------------------------------------------------------------------ layout
FONTS_V = hsh(os.path.join(ROOT, 'fonts', 'fonts.css'))

def head(key, title, desc, jsonld, extra='', paths=None):
    it, en = paths or URL[key]
    path = it if L == 'it' else en
    css = f'/site.css?v={hsh(os.path.join(ROOT, "site.css"))}'
    data = json.dumps(jsonld, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return f'''<!doctype html>
<html lang="{L}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<link rel="preload" href="/fonts/figtree-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/outfit-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/fonts/fonts.css?v={FONTS_V}">
<link rel="stylesheet" href="{css}">
<script>try{{var t=localStorage.getItem("ck-theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<script>window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script>
<script defer src="/_vercel/insights/script.js"></script>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{path}">
<link rel="alternate" hreflang="it" href="{SITE}{it}">
<link rel="alternate" hreflang="en" href="{SITE}{en}">
<link rel="alternate" hreflang="x-default" href="{SITE}{it}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cutting Knots">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Cutting Knots">
<meta property="og:locale" content="{T('it_IT', 'en_US')}">
<meta property="og:locale:alternate" content="{T('en_US', 'it_IT')}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#0B1015">
{extra}<script type="application/ld+json">{data}</script>
</head>
<body>
<a class="skip" href="#main">{T('Vai al contenuto', 'Skip to content')}</a>
'''

def nav_items():
    return [('lavori', T('Lavori', 'Work')), ('chi', T('Chi siamo', 'About'))]

def divisions():
    return [('enterprise', 'Enterprise', T('Progetti, software e AI', 'Projects, software and AI')),
            ('academy', 'AI Academy', T('Formazione AI su misura', 'Tailored AI training')),
            ('small', 'Essentials', T('Soluzioni mirate per piccole imprese', 'Focused solutions for small businesses'))]

def header(key, alt=None):
    other = 'en' if L == 'it' else 'it'
    alt = alt or u(key, other)
    cur = lambda k: ' aria-current="page"' if k == key else ''
    in_div = key in ('enterprise', 'academy', 'small') or key in SERVICE_KEYS
    chev = '<svg aria-hidden="true" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>'
    sub = lambda k: ('<div class="dd-sub">' + ''.join(f'<a href="{u(x)}"{cur(x)}>{service_name(x)}</a>' for x in SERVICE_KEYS) + '</div>') if k == 'enterprise' else ''
    panel = ''.join(f'<a href="{u(k)}"{cur(k)}><b><span>Cutting Knots</span> {n}</b><small>{d}</small></a>{sub(k)}' for k, n, d in divisions())
    dd = (f'<div class="dd"><button class="dd-btn{" on" if in_div else ""}" type="button" aria-expanded="false" aria-controls="dd-div">{T("Divisioni", "Divisions")} {chev}</button>'
          f'<div class="dd-panel" id="dd-div" hidden>{panel}</div></div>')
    links = dd + ''.join(f'<a href="{u(k)}"{cur(k)}>{n}</a>' for k, n in nav_items())
    big = (f'<p class="sheet-k">{T("Le nostre divisioni", "Our divisions")}</p>'
           + ''.join(f'<a class="big div" href="{u(k)}"{cur(k)}>{n}<small>{d}</small></a>'
                     + (('<div class="sheet-sub">' + ''.join(f'<a href="{u(x)}"{cur(x)}>{service_name(x)}</a>' for x in SERVICE_KEYS) + '</div>') if k == 'enterprise' else '')
                     for k, n, d in divisions())
           + '<p class="sheet-k">Cutting Knots</p>'
           + ''.join(f'<a class="big" href="{u(k)}"{cur(k)}>{n}</a>' for k, n in nav_items()))
    lang = (f'<b>IT</b> · <a href="{alt}" lang="en" hreflang="en">EN</a>' if L == 'it'
            else f'<a href="{alt}" lang="it" hreflang="it">IT</a> · <b>EN</b>')
    return f'''<header class="hd">
  <div class="hd-in">
    <a class="logo" href="{u('home')}" aria-label="{T('Cutting Knots, pagina iniziale', 'Cutting Knots, home page')}"><img src="/img/ck-logo-white.svg" alt="Cutting Knots" width="152" height="28"></a>
    <nav class="hd-links" aria-label="{T('Principale', 'Main')}">{links}</nav>
    <div class="hd-tools">
      <span class="lang">{lang}</span>
      <button class="iconbtn" type="button" data-theme-toggle aria-label="{T('Cambia tema', 'Switch theme')}">{SUN}</button>
    </div>
    <a class="btn cta-sm" href="{u('contatti')}">{T('Contattaci', 'Contact us')}</a>
    <button class="iconbtn menubtn" type="button" id="menu-btn" aria-expanded="false" aria-controls="sheet" aria-label="{T('Apri il menu', 'Open the menu')}">
      <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 8h16M4 16h16"/></svg>
    </button>
  </div>
</header>
<nav class="sheet" id="sheet" aria-label="Menu" hidden>
  {big}
  <div class="sheet-foot">
    <div style="display:flex;justify-content:space-between;align-items:center"><span class="lang" style="padding:0;font-size:15px">{lang}</span>
      <button class="btn btn-ghost" type="button" data-theme-toggle style="min-height:44px">{T('Cambia tema', 'Switch theme')}</button></div>
    <a class="btn btn-accent" href="{u('contatti')}">{T('Contattaci', 'Contact us')}</a>
  </div>
</nav>
'''

def footer():
    col = lambda title, items: f'<div><h2>{title}</h2>' + ''.join(f'<a href="{h}"{a}>{t}</a>' for t, h, a in items) + '</div>'
    return f'''<footer class="site-foot">
  <div class="wrap">
    <div class="f-brand"><a href="{u('home')}" style="color:var(--fg);display:block;width:180px">{LOGO.replace('<svg ', '<svg style="width:100%;height:auto;display:block" ', 1)}</a>
      <p>{T('Cutting Knots: il vostro reparto tecnologico esterno. AI, software e formazione per le aziende.', 'Cutting Knots: your external technology department. AI, software and training for companies.')}</p></div>
    <div class="f-cols">
      {col(T('Divisioni', 'Divisions'), [('Enterprise', u('enterprise'), ''), ('AI Academy', u('academy'), ''), ('Essentials', u('small'), '')])}
      {col('Enterprise', [(service_name(k), u(k), '') for k in SERVICE_KEYS])}
      {col(T('Azienda', 'Company'), [(T('Lavori', 'Work'), u('lavori'), ''), (T('Chi siamo', 'About'), u('chi'), ''), (T('Richiedi il software', 'Request the software'), u('software'), '')])}
      {col(T('Contatti', 'Contact'), [(EMAIL, 'mailto:' + EMAIL, ''), ('LinkedIn', LINKEDIN, ' rel="noopener"'), (T('Scriveteci', 'Write to us'), u('contatti'), '')])}
    </div>
    <div class="f-bottom">
      <span>© 2026 Cutting Knots · <a href="{u('privacy')}">{T('Privacy', 'Privacy')}</a></span>
      <div class="themes" role="group" aria-label="{T('Tema', 'Theme')}"><button type="button" data-theme-set="auto" aria-pressed="true">{T('Automatico', 'Auto')}</button><button type="button" data-theme-set="light" aria-pressed="false">{T('Chiaro', 'Light')}</button><button type="button" data-theme-set="dark" aria-pressed="false">{T('Scuro', 'Dark')}</button></div>
      <a class="egg" href="{u('villaggio')}">▶ {T('PREMI START', 'PRESS START')}</a>
    </div>
  </div>
</footer>
<script src="/site.js?v={hsh(os.path.join(ROOT, 'site.js'))}" defer></script>
</body>
</html>
'''

def band(eyebrow, h1, lead, acts='', cls=''):
    return f'''<section class="band {cls}">
  {MARK}
  <div class="wrap">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
    {f'<div class="acts">{acts}</div>' if acts else ''}
  </div>
</section>
'''

def close(title=None, text=None, subj=None, cta=None):
    title = title or T('Qual è il nodo che vi fa perdere più <em>tempo</em>?', 'Which knot is costing you the most <em>time</em>?')
    text = text or T('Raccontatecelo in poche righe: cosa fate e dove il lavoro si inceppa. Vi rispondiamo entro due giorni lavorativi con una prima idea di come affrontarlo.',
                     'Tell us in a few lines: what you do and where the work gets stuck. We reply within two working days with a first idea of how to tackle it.')
    subj = subj or T('Il nostro nodo', 'Our knot')
    cta = cta or T('Raccontateci il vostro nodo', 'Tell us about your knot')
    return f'''<section class="sec" style="padding-top:24px">
  <div class="wrap">
    <div class="close">
      <h2 class="h2" style="font-size:clamp(28px,4vw,44px)">{title}</h2>
      <p>{text}</p>
      <p class="mail">{EMAIL}</p>
      <div class="acts">
        <a class="btn btn-accent" href="{mailto(subj)}">{cta} {ARROW}</a>
        <button class="btn btn-ghost" type="button" data-copy="{EMAIL}">{T("Copia l'indirizzo", 'Copy the address')}</button>
      </div>
      <p class="sr" role="status" id="copy-status"></p>
    </div>
  </div>
</section>
'''

def webpage(key, title, desc, crumbs=True):
    g = [] if key == 'home' else [org()]
    g += [{"@type": "WebPage", "@id": f"{SITE}{u(key)}#page", "url": f"{SITE}{u(key)}", "name": title, "description": desc,
          "inLanguage": L, "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{SITE}/#org"}}]
    if crumbs and key != 'home':
        g.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Cutting Knots", "item": f"{SITE}{u('home')}"},
            {"@type": "ListItem", "position": 2, "name": title.split(' · ')[0], "item": f"{SITE}{u(key)}"}]})
    return g

def org():
    return {"@type": "Organization", "@id": f"{SITE}/#org", "name": "Cutting Knots", "alternateName": ["CuttingKnots", "Cutting Knots Enterprise", "Cutting Knots AI Academy"], "url": f"{SITE}/",
            "areaServed": {"@type": "Country", "name": "Italia"},
            "logo": f"{SITE}/android-chrome-512x512.png", "image": f"{SITE}/og-image.png", "email": EMAIL, "sameAs": [LINKEDIN],
            "slogan": T('Tagliamo nodi. Costruiamo soluzioni.', 'We cut knots. We build solutions.'),
            "description": T("Il reparto tecnologico esterno delle aziende: AI, software e formazione per migliorare i processi di ogni reparto. Cutting Knots Enterprise realizza progetti, software e soluzioni AI; Cutting Knots AI Academy forma le persone; Cutting Knots Essentials segue le piccole imprese.",
                             "The external technology department for companies: AI, software and training to improve the processes of every department. Cutting Knots Enterprise delivers projects, software and AI solutions; Cutting Knots AI Academy trains people; Cutting Knots Essentials serves small businesses."),
            "department": [{"@type": "Organization", "name": "Cutting Knots Enterprise", "url": f"{SITE}{u('enterprise')}"},
                           {"@type": "Organization", "name": "Cutting Knots AI Academy", "url": f"{SITE}{u('academy')}"},
                           {"@type": "Organization", "name": "Cutting Knots Essentials", "url": f"{SITE}{u('small')}"}],
            "knowsAbout": ["Intelligenza artificiale", "Agenti AI", "LLM", "RAG", "OCR", "Computer vision", "Automazione dei processi", "Formazione sull'intelligenza artificiale",
                           "Integrazione di sistemi", "ERP", "PLM", "SAP", "Teamcenter", "Mendix", "Low-code", "Modelli 3D", "Sviluppo software su misura", "Industria 4.0", "Industria 5.0"],
            "contactPoint": {"@type": "ContactPoint", "email": EMAIL, "contactType": "sales", "availableLanguage": ["Italian", "English"]}}

def faq_block(items, title):
    q = ''.join(f'<details name="faq"><summary>{esc(a)}{PLUS}</summary><p>{esc(b)}</p></details>' for a, b in items)
    return f'''<section id="faq" class="sec">
  <div class="wrap faq-grid">
    <h2 class="h2" style="margin-bottom:12px">{title}</h2>
    <div class="faq">{q}</div>
  </div>
</section>
'''

def faq_ld(items, key):
    return {"@type": "FAQPage", "@id": f"{SITE}{u(key)}#faq", "inLanguage": L,
            "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in items]}

def prod_cards():
    return work_cards(works('prodotto'))

def method_block(cls='sec', kicker=None):
    st = [(T('Analisi', 'Analysis'), T('Comprensione di processi e criticità.', 'Understanding processes and pain points.'), T('Mappa delle opportunità', 'Map of opportunities')),
          (T('Valutazione', 'Assessment'), T('Analisi di fattibilità e priorità.', 'Feasibility and priorities.'), T('Soluzioni prioritarie', 'Priority solutions')),
          (T('Progettazione', 'Design'), T('Definizione della soluzione.', 'Defining the solution.'), T('Piano di intervento', 'Delivery plan')),
          (T('Sviluppo', 'Development'), T('Realizzazione e configurazione.', 'Building and configuring.'), T('Soluzione funzionante', 'A working solution')),
          (T('Implementazione', 'Implementation'), T('Integrazione e avviamento.', 'Integration and go-live.'), T('Soluzione operativa', 'A solution in operation')),
          (T('Evoluzione', 'Evolution'), T('Supporto e miglioramento.', 'Support and improvement.'), T('Sviluppo continuo', 'Continuous development'))]
    pr = [(T('Prima di sviluppare,', 'Before building,'), T('valutiamo se esiste già una soluzione adatta.', 'we check whether a suitable solution already exists.')),
          (T('Il percorso', 'The path'), T('si definisce insieme al cliente.', 'is defined together with the client.')),
          (T('Gli obiettivi misurabili', 'Measurable goals'), T("si concordano fin dall'inizio.", 'are agreed from the start.'))]
    return f'''<section class="{cls}" id="metodo">
  <div class="wrap stack">
    <p class="kicker">{kicker or T('Come lo facciamo', 'How we do it')}</p>
    <h2 class="h2">{T('Prima capiamo, poi <em>costruiamo</em>.', 'First we understand, then we <em>build</em>.')}</h2>
    <p class="lead">{T('Sei passi, ognuno con un risultato che resta a voi. Il percorso si decide insieme e gli obiettivi si misurano.', 'Six steps, each with a result you keep. We decide the path together, and the goals are measurable.')}</p>
    {timeline(st, 't6')}
    <h3 class="sub-k">{T('Le regole che seguiamo', 'The rules we follow')}</h3>
    <ul class="principles">{''.join(f'<li><b>{a}</b> {b}</li>' for a, b in pr)}</ul>
  </div>
</section>
'''

def why_block(cls='sec'):
    pts = [(T('Prima il problema', 'The problem comes first'), T("Non vendiamo una tecnologia: partiamo da cosa non funziona e da quanto vi costa. L'AI è uno strumento, non l'obiettivo.", "We don't sell a technology: we start from what isn't working and what it costs you. AI is a tool, not the goal.")),
           (T("Dall'analisi all'evoluzione", 'From analysis to evolution'), T('Lo stesso team capisce il problema, progetta, sviluppa, avvia e migliora nel tempo. Non dovete coordinare fornitori diversi.', "The same team understands the problem, designs, builds, launches and improves over time. You don't have to coordinate different suppliers.")),
           (T('Con quello che avete già', 'With what you already have'), T('Non vi chiediamo di cambiare tutto: lavoriamo con le persone e i sistemi già presenti in azienda.', "We don't ask you to change everything: we work with the people and systems already in your company.")),
           (T('Costruiamo e insegniamo', 'We build and we teach'), T("Oltre a realizzare, formiamo: così il vostro team diventa più autonomo, invece di dipendere da noi.", 'Besides building, we train: so your team becomes more independent, instead of depending on us.'))]
    return f'''<section class="{cls}" id="perche">
  <div class="wrap stack">
    <p class="kicker">{T('Perché Cutting Knots', 'Why Cutting Knots')}</p>
    <h2 class="h2">{T('Problemi complessi, soluzioni <em>chiare</em>.', 'Complex problems, clear <em>solutions</em>.')}</h2>
    <ul class="grid g4">{''.join(f'<li class="card"><h3>{a}</h3><p>{b}</p></li>' for a, b in pts)}</ul>
  </div>
</section>
'''

def divisions_block():
    pillars = [(T('Automatizzare', 'Automate'), T("Togliamo alle persone il lavoro ripetitivo: documenti letti in automatico, assistenti AI che rispondono, attività che vanno avanti da sole.", 'We take repetitive work off people: documents read automatically, AI assistants that answer, tasks that move forward on their own.')),
               (T('Costruire e collegare', 'Build and connect'), T('Software disegnato su come lavorate davvero, e sistemi che finalmente si scambiano i dati senza passaggi a mano.', 'Software designed around how you actually work, and systems that finally exchange data without manual steps.')),
               (T('Formare', 'Train'), T("Persone che sanno usare l'intelligenza artificiale sul proprio lavoro, e riconoscono da sole dove può aiutarle.", 'People who can use artificial intelligence on their own work, and spot for themselves where it can help.'))]
    lk = lambda k, n: f'<a href="{u(k)}">{n}</a>'
    links = [lk('svc-ai', T('AI e automazione', 'AI and automation')),
             lk('svc-software', T('Sviluppo software', 'Software development')) + ' · ' + lk('svc-integrazione', T('Integrazione di sistemi', 'System integration')),
             lk('academy', 'Cutting Knots AI Academy')]
    D = [('enterprise', 'Enterprise', T('Progetti, software e AI', 'Projects, software and AI'), T('La divisione che progetta e realizza: software su misura, intelligenza artificiale, integrazioni, consulenza. E i nostri prodotti.', 'The division that designs and builds: custom software, artificial intelligence, integrations, consulting. And our own products.')),
         ('academy', 'AI Academy', T('Formazione', 'Training'), T("La divisione che forma: percorsi pratici sull'intelligenza artificiale, costruiti sulle attività reali di ogni team.", "The division that trains: hands-on artificial intelligence paths, built on each team's real work."))]
    cards = ''.join(f'''<li class="card div{" hl" if i == 0 else ""}"><p class="tag">{t}</p><h3><span>Cutting Knots</span>{n}</h3><p>{d}</p>{more(u(k), T('Scopri', 'Explore') + ' ' + n)}</li>''' for i, (k, n, t, d) in enumerate(D))
    return f'''<section class="sec alt" id="divisioni">
  <div class="wrap stack">
    <p class="kicker">{T('Cosa facciamo', 'What we do')}</p>
    <h2 class="h2">{T('Tre modi per sciogliere un <em>nodo</em>.', 'Three ways to untie a <em>knot</em>.')}</h2>
    <ol class="pillars num">{''.join(f'<li><span>{i:02d}</span><h3>{a}</h3><p>{b}</p><p class="pl-links">{l}</p></li>' for i, ((a, b), l) in enumerate(zip(pillars, links), 1))}</ol>
    <ul class="grid g2" style="margin-top:28px">{cards}</ul>
    <p class="lead">{T("Possiamo intervenire su un singolo progetto o diventare, nel tempo, il vostro reparto tecnologico esterno.", 'We can step in on a single project or, over time, become your external technology department.')}</p>
  </div>
</section>
'''

def ico(path): return f'<span class="ico" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{path}</svg></span>'

def more(href, text): return f'<a class="more" href="{href}">{text} {ARROW}</a>'

# ------------------------------------------------------------------ pages
def home_faq():
    return [
        (T('Cosa fa Cutting Knots?', 'What does Cutting Knots do?'),
         T("Aiutiamo le aziende a togliere i colli di bottiglia dai loro processi: sviluppiamo software su misura, introduciamo l'intelligenza artificiale dove fa risparmiare tempo, colleghiamo i sistemi e formiamo le persone. Lo facciamo con due divisioni: Cutting Knots Enterprise, che progetta e realizza, e Cutting Knots AI Academy, che forma.",
           'We help companies remove the bottlenecks from their processes: we build custom software, bring in artificial intelligence where it saves time, connect systems and train people. We do it through two divisions: Cutting Knots Enterprise, which designs and builds, and Cutting Knots AI Academy, which trains.')),
        (T("Che differenza c'è tra Enterprise e AI Academy?", "What's the difference between Enterprise and AI Academy?"),
         T("Enterprise costruisce: software su misura, AI, integrazioni, consulenza e i nostri prodotti. AI Academy forma: percorsi pratici per persone e team. Si sceglie in base al bisogno, e si possono usare anche separatamente.",
           'Enterprise builds: custom software, AI, integrations, consulting and our own products. AI Academy trains: hands-on paths for people and teams. You choose based on what you need, and you can use either on its own.')),
        (T('I vostri prodotti si possono già usare?', 'Can I already use your products?'),
         T('Dipende dal prodotto: FORMA Simplifier è in fase pilota, VIGIL è un prototipo che usa dati simulati, AIDA e ORION sono in sviluppo. Per ognuno indichiamo lo stato reale e cosa si può fare oggi.',
           'It depends on the product: FORMA Simplifier is in pilot, VIGIL is a prototype using simulated data, AIDA and ORION are in development. For each one we state its real status and what can be done today.')),
        (T("Che corsi sull'intelligenza artificiale fate?", 'What AI courses do you run?'),
         T("Quattro percorsi di AI Academy: AI Awareness, AI Productivity, AI Development e AI Department Development. Ogni percorso è costruito sulle attività reali dei vostri reparti, in presenza, online o in workshop pratico.",
           "Four AI Academy paths: AI Awareness, AI Productivity, AI Development and AI Department Development. Each one is built on your departments' real work, in person, online or as a hands-on workshop.")),
        (T('Lavorate anche con le piccole imprese?', 'Do you work with small businesses too?'),
         T('Sì, con Cutting Knots Essentials: siti web, e-commerce e piccoli gestionali su misura per negozi, studi professionali, associazioni e artigiani, con tempi e investimenti contenuti.',
           'Yes, with Cutting Knots Essentials: websites, online shops and small custom management tools for shops, professional practices, clubs and craft businesses, with limited time and investment.')),
        (T('Come si comincia?', 'How do we start?'),
         T('Da un problema concreto. Ci scrivete cosa fate e dove il lavoro si inceppa, ne parliamo insieme e vi proponiamo un primo passo. Rispondiamo entro due giorni lavorativi.',
           "From a real problem. You tell us what you do and where the work gets stuck, we talk it through and propose a first step. We reply within two working days.")),
    ]

def page_home():
    title = T('Cutting Knots · Software, AI e formazione per le aziende', 'Cutting Knots · Software, AI and training for companies')
    desc = T('Il vostro reparto tecnologico esterno: troviamo dove il lavoro si inceppa e lo risolviamo con software su misura, intelligenza artificiale, integrazioni e formazione.',
             'Your external technology department: we find where work gets stuck and fix it with custom software, artificial intelligence, system integration and training.')
    faq = home_faq()
    ld = {"@context": "https://schema.org", "@graph": [org(), {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "Cutting Knots", "alternateName": ["CuttingKnots", "cuttingknots.com"], "inLanguage": ["it", "en"], "publisher": {"@id": f"{SITE}/#org"}}]
          + webpage('home', title, desc) + [faq_ld(faq, 'home')]}
    pre = '<link rel="preload" as="image" type="image/avif" href="/img/horizon-1200.avif" imagesrcset="/img/horizon-1200.avif 1200w, /img/horizon-2400.avif 2400w" imagesizes="100vw" fetchpriority="high">\n'
    body = f'''<main id="main" tabindex="-1">
<section class="scene" id="top" aria-label="{T('Introduzione', 'Introduction')}">
  <div class="pin">
    {picture('/img/horizon-1200.jpg', '', 1200, 675, ' class="sky" fetchpriority="high"', [('/img/horizon-1200.jpg', 1200), ('/img/horizon-2400.jpg', 2400)], '100vw')}
    <div class="wrap copy">
      <p class="eyebrow">{T('Cutting Knots · il vostro reparto tecnologico esterno', 'Cutting Knots · your external technology department')}</p>
      <h1>{T('Tagliamo nodi. Costruiamo soluzioni.', 'We cut knots. We build solutions.')}</h1>
      <p class="sub">{T('Troviamo i punti in cui il lavoro della vostra azienda si inceppa e li sciogliamo: con software su misura, intelligenza artificiale e persone formate a usarla.', "We find the places where your company's work gets stuck, and untangle them: with custom software, artificial intelligence and people trained to use it.")}</p>
    </div>
    <svg class="sym" id="sym" role="img" aria-label="{T('Il nodo di Cutting Knots, tagliato dalla sua barra arancione', 'The Cutting Knots knot, cut by its orange bar')}" viewBox="-12 -12 330 284">
      <defs>
        <clipPath id="cutclip"><polygon id="cutp" points="-2000,-2000 2000,-2000 2000,2000 -2000,2000"/></clipPath>
        <path id="kp" d="{KN['REST']}"/>
        <path id="bp" clip-path="url(#cutclip)" d="{KN['BR']}"/>
        <clipPath id="cpA"><polygon points="-600,-600 844,-471 -531,724"/></clipPath>
        <clipPath id="cpB"><polygon points="843,-472.1 900,900 -532,722.9"/></clipPath>
      </defs>
      <path id="bar" class="bar" d="{KN['CUT']}"/>
      <g class="body">
        <g id="ha"><g clip-path="url(#cpA)"><use href="#kp"/><use href="#bp"/></g></g>
        <g id="hb"><g clip-path="url(#cpB)"><use href="#kp"/><use href="#bp"/></g></g>
        <path d="{KN['MID']}"/>
      </g>
      <path class="ol" id="ol" pathLength="1" d="{KN['U']}"/>
    </svg>
    <div class="threads wrap">
      <svg viewBox="0 0 400 120" preserveAspectRatio="none" aria-hidden="true">
        <path id="t1" pathLength="100" d="M200 0 L200 118" stroke="#FD3F03" stroke-width="4"/>
        <path id="t2" pathLength="100" d="M200 0 C 200 70, 72 46, 72 118" stroke="#FFFFFF" stroke-width="2.5"/>
        <path id="t3" pathLength="100" d="M200 0 C 200 70, 328 46, 328 118" stroke="#9AA4AE" stroke-width="1.5"/>
      </svg>
      <div class="tl" id="tl">
        <a class="pill" href="{u('academy')}" style="left:18%;background:#fff;color:#0F151B">AI Academy</a>
        <a class="pill" href="{u('enterprise')}" style="left:50%;background:var(--accent);color:var(--on-accent)">Enterprise</a>
        <a class="pill pill-quiet" href="{u('small')}" style="left:82%">Essentials</a>
      </div>
    </div>
    <p class="hint" id="hint" aria-hidden="true">{T('Scorri', 'Scroll')}
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 5v14M6 13l6 6 6-6"/></svg></p>
  </div>
</section>
''' + depts_block() + divisions_block() + f'''
<section id="academy" class="sec">
  <div class="wrap stack">
    <p class="eyebrow" style="color:var(--accent-text)">Cutting Knots AI Academy</p>
    <h2 class="h2">{T("L'AI serve davvero quando la sanno usare le <em>persone</em>.", 'AI only pays off when your <em>people</em> know how to use it.')}</h2>
    <p class="lead">{T("Quattro percorsi pratici, costruiti sulle offerte, le email e i report che il vostro team prepara ogni giorno. Non c'è una scala obbligata: si parte da dove serve.",
                       "Four hands-on paths, built on the quotes, emails and reports your team produces every day. There's no fixed ladder: you start where you need to.")}</p>
    {path_cards(compact=True)}
    <div class="acts" style="margin-top:8px">
      <a class="btn btn-ink" href="{u('academy')}">{T('Scopri AI Academy', 'Explore AI Academy')}</a>
      <a class="btn btn-soft" href="{mailto(T('AI Academy – percorso su misura', 'AI Academy – tailored path'))}">{T('Chiedi un percorso su misura', 'Ask for a tailored path')}</a>
    </div>
  </div>
</section>

<section id="enterprise" class="sec ent">
  <div class="wrap stack">
    <p class="eyebrow">{T('Cutting Knots Enterprise · i nostri prodotti', 'Cutting Knots Enterprise · our products')}</p>
    <h2 class="h2">{T('Software nostro, con lo stato <em>dichiarato</em>.', 'Our own software, with its status <em>stated</em>.')}</h2>
    <p class="lead">{T('Oltre ai progetti su misura sviluppiamo prodotti nostri. Per ognuno diciamo a che punto è davvero: cosa fa già e cosa manca. Preferiamo un prototipo dichiarato a una promessa.',
                       "Alongside custom projects we build our own products. For each one we say where it really stands: what it already does and what is still missing. We'd rather show an honest prototype than make a promise.")}</p>
    {prod_cards()}
    <div class="acts" style="margin-top:8px"><a class="btn btn-white" href="{u('enterprise')}">{T('Scopri Cutting Knots Enterprise', 'Explore Cutting Knots Enterprise')}</a><a class="btn btn-ghost" href="{u('lavori')}">{T('Tutti i lavori', 'All our work')}</a></div>
  </div>
</section>
''' + cases_block('sec alt') + why_block('sec') + method_block('sec alt') + collab_block('sec') + f'''
<section id="essentials"><div class="wrap"><p class="small"><span aria-hidden="true"></span>{T('Per le piccole imprese: siti web, e-commerce e piccoli gestionali su misura con', 'For small businesses: websites, online shops and small custom management tools with')}&nbsp;<a href="{u('small')}" style="font-weight:600">Cutting Knots Essentials</a></p></div></section>
'''
    return head('home', title, desc, ld, pre) + header('home') + body + faq_block(faq, T('Domande frequenti', 'Frequently asked questions')) + close() + '</main>\n' + footer()

def steps(items):
    return '<ol class="steps">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in items) + '</ol>'

def page_enterprise():
    title = T('Cutting Knots Enterprise · Software su misura, AI e integrazioni', 'Cutting Knots Enterprise · Custom software, AI and integration')
    desc = T('Software su misura, intelligenza artificiale, integrazioni tra sistemi e consulenza tecnologica per le aziende, più i nostri prodotti: si parte dal problema, non dalla tecnologia.',
             'Custom software, artificial intelligence, system integration and technology consulting for companies, plus our own products: we start from the problem, not the technology.')
    modes = [(T('Un nostro prodotto', 'One of our products'), T('Software che abbiamo già sviluppato, configurato sulla vostra realtà.', 'Software we have already built, configured for your setting.'), T('Il prodotto, configurato.', 'The product, configured.'), T('Demo, pilota, adozione.', 'Demo, pilot, adoption.'), '#prodotti'),
             (T('Un progetto su misura', 'A custom project'), T('Una soluzione progettata intorno al vostro problema.', 'A solution designed around your problem.'), T('Un progetto, con il suo preventivo.', 'A project, with its quote.'), T('Analisi, sviluppo, integrazione.', 'Analysis, development, integration.'), '#progetti'),
             (T('Le nostre competenze', 'Our expertise'), T('Le tecnologie, i sistemi e le piattaforme che conosciamo, al vostro fianco.', 'The technologies, systems and platforms we know, working alongside you.'), T('Consulenza e affiancamento.', 'Consulting and hands-on support.'), T('Consulenza, ricerca e sviluppo.', 'Consulting, research and development.'), '#casi')]
    mcards = ''.join(f'''<li class="card mode{" hl" if i == 0 else ""}"><p class="pnum">{i:02d}</p><h3>{a}</h3><dl><div><dt>{T("Cos'è", 'What it is')}</dt><dd>{b}</dd></div><div><dt>{T('Cosa ottenete', 'What you get')}</dt><dd>{c}</dd></div><div><dt>{T('Come si procede', 'How it works')}</dt><dd>{d}</dd></div></dl><a class="more" href="{h}">{T('Vedi', 'See')} {ARROW}</a></li>''' for i, (a, b, c, d, h) in enumerate(modes, 1))
    probs = [(T('Informazioni disperse e documenti difficili da gestire', 'Scattered information and hard-to-manage documents'), T('Knowledge base, analisi documentale, interrogazione dei dati', 'Knowledge base, document analysis, data querying'), T('Informazioni trovate in pochi secondi, meno tempo perso a cercare', 'Information found in seconds, less time lost searching')),
             (T('Attività manuali e ripetitive', 'Manual, repetitive work'), T('Workflow, automazioni e agenti AI', 'Workflows, automations and AI agents'), T('Meno lavoro manuale, processi più efficienti', 'Less manual work, more efficient processes')),
             (T('Sistemi che non dialogano', "Systems that don't talk"), T('Integrazione e centralizzazione dei dati (ERP, PLM, API)', 'Data integration and centralisation (ERP, PLM, APIs)'), T('Dati allineati e nessuna discrepanza tra i sistemi', 'Aligned data and no mismatches between systems')),
             (T('Processi difficili da misurare', 'Processes that are hard to measure'), T('Computer vision, analisi dati, KPI', 'Computer vision, data analysis, KPIs'), T('Indicatori affidabili su cui prendere decisioni', 'Reliable indicators to base decisions on'))]
    rows = ''.join(f'<li class="prow"><div><span>{T("Problema", "Problem")}</span>{a}</div><div><span>{T("Possibile intervento", "Possible approach")}</span>{b}</div><div><span>{T("Beneficio atteso", "Expected benefit")}</span>{c}</div></li>' for a, b, c in probs)
    custom = [(T('Automazione documentale', 'Document automation'), T('Fatture, ordini e documenti registrati a mano.', 'Invoices, orders and documents recorded by hand.'), T('Estrazione automatica dei dati con OCR e AI, controllo e riconciliazione.', 'Automatic data extraction with OCR and AI, checks and reconciliation.'), T('Meno inserimenti manuali ed errori.', 'Fewer manual entries and errors.')),
              (T('Integrazione tra sistemi', 'Systems integration'), T('ERP, PLM e gestionali che non si parlano.', "ERP, PLM and business systems that don't talk."), T('Integrazione e flussi di dati automatici tra i sistemi.', 'Integration and automatic data flows between systems.'), T('Dati allineati, niente doppi inserimenti.', 'Aligned data, no double entry.')),
              (T('Applicazioni AI per attività operative', 'AI applications for operations'), T('Richieste interne, offerte e controlli che richiedono tempo.', 'Internal requests, quotes and checks that take time.'), T('Assistenti e agenti AI su misura per il reparto.', 'Assistants and AI agents built for the department.'), T('Risposte più rapide, persone su attività di valore.', 'Faster answers, people on valuable work.'))]
    ccards = ''.join(f'<li class="card"><h3>{a}</h3><dl><div><dt>{T("Problema", "Problem")}</dt><dd>{b}</dd></div><div><dt>{T("Soluzione", "Solution")}</dt><dd>{c}</dd></div><div><dt>{T("Beneficio atteso", "Expected benefit")}</dt><dd>{d}</dd></div></dl></li>' for a, b, c, d in custom)
    body = band('Cutting Knots Enterprise', T('Software e AI che entrano davvero nei vostri <em>processi</em>.', 'Software and AI that actually make it into your <em>processes</em>.'),
                T('Enterprise è la divisione che progetta e realizza: software su misura, intelligenza artificiale, integrazioni tra sistemi e consulenza tecnologica, oltre ai nostri prodotti. Per chi vuole risolvere un problema preciso, non comprare una tecnologia.',
                  'Enterprise is the division that designs and builds: custom software, artificial intelligence, system integration and technology consulting, plus our own products. For companies that want to solve a specific problem, not buy a technology.'),
                f'<a class="btn btn-white" href="{mailto(T("Cutting Knots Enterprise – nuovo progetto", "Cutting Knots Enterprise – new project"))}">{T("Parliamo del vostro progetto", "Let’s talk about your project")}</a><a class="btn btn-ghost" href="#prodotti">{T("Vedi i prodotti", "See the products")}</a>')
    body += f'''<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Tre strade', 'Three routes')}</p>
    <h2 class="h2">{T('Un prodotto pronto, un progetto su misura o le nostre <em>competenze</em>.', 'A ready product, a custom project or our <em>expertise</em>.')}</h2>
    <p class="lead">{T('Tre modi di arrivare alla soluzione, con un unico interlocutore. Spesso si parte da uno e si arriva agli altri.', 'Three ways to reach the solution, with one point of contact. Often you start with one and end up using the others.')}</p>
    <ul class="grid g3">{mcards}</ul>
  </div>
</section>
<section class="sec alt">
  <div class="wrap stack">
    <p class="kicker">{T('Da dove partiamo', 'Where we start')}</p>
    <h2 class="h2">{T('Partiamo dal problema, non dalla <em>tecnologia</em>.', 'We start from the problem, not the <em>technology</em>.')}</h2>
    <p class="lead">{T('Quattro situazioni che incontriamo spesso, e il modo in cui si possono affrontare.', 'Four situations we see often, and how they can be tackled.')}</p>
    <ul class="ptable">{rows}</ul>
    <p class="lead"><b style="color:var(--fg)">{T("L'AI è uno strumento, non l'obiettivo.", 'AI is a tool, not the goal.')}</b></p>
  </div>
</section>
''' + services_block('sec', heading=T('Quattro servizi per arrivare alla <em>soluzione</em>.', 'Four services to reach the <em>solution</em>.')) + f'''<section class="sec ent" id="prodotti">
  <div class="wrap stack">
    <p class="eyebrow">{T('I nostri prodotti', 'Our products')}</p>
    <h2 class="h2">{T('Quattro prodotti, quattro esigenze <em>precise</em>.', 'Four products, four <em>specific</em> needs.')}</h2>
    <p class="lead">{T('Per ognuno diciamo a che punto è davvero e cosa si può fare già oggi.', 'For each one we say where it really stands and what can already be done today.')}</p>
    {prod_cards()}
    {more(u('lavori'), T('Prodotti ed esperienze del team', 'Products and team experience'))}
  </div>
</section>
<section class="sec" id="progetti">
  <div class="wrap stack">
    <p class="kicker">{T('Progetti su misura', 'Custom projects')}</p>
    <h2 class="h2">{T('Che forma può avere un progetto su <em>misura</em>.', 'What a custom project can look <em>like</em>.')}</h2>
    <p class="lead">{T('Tre problemi che si incontrano in molte aziende, e un modo per risolverli.', 'Three problems many companies share, and one way to solve each.')}</p>
    <ul class="grid g3">{ccards}</ul>
  </div>
</section>
''' + cases_block('sec alt').replace(T('Casi applicativi · esperienze del team', 'Use cases · team experience'), T('Competenze tecnologiche · esperienze del team', 'Technology expertise · team experience'), 1) + method_block('sec') + collab_block('sec alt', training=False) + f'''<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Tecnologie su cui il team ha lavorato', 'Technologies our team has worked with')}</p>
    <ul class="chips">{''.join(f'<li>{t}</li>' for t in ['SAP', 'Teamcenter', 'Mendix', 'LLM', T('Agenti AI', 'AI agents'), 'RAG', 'OCR', 'Computer vision', 'SQL', 'API', 'MCP'])}</ul>
  </div>
</section>
'''
    ld = {"@context": "https://schema.org", "@graph": webpage('enterprise', title, desc)}
    return head('enterprise', title, desc, ld) + header('enterprise') + '<main id="main" tabindex="-1">\n' + body + close(T('Avete un problema da <em>risolvere</em>?', 'Got a problem to <em>solve</em>?'), T('Raccontateci di cosa avete bisogno: valutiamo insieme se basta uno dei nostri prodotti o se serve un progetto su misura. Rispondiamo entro due giorni lavorativi.', 'Tell us what you need: together we work out whether one of our products is enough or a custom project is needed. We reply within two working days.'), T('Cutting Knots Enterprise – nuovo progetto', 'Cutting Knots Enterprise – new project'), T("Raccontateci l'esigenza", 'Tell us what you need')) + '</main>\n' + footer()

def small_faq():
    return [(T('Quanto costa?', 'How much does it cost?'), T('Dipende da cosa vi serve. Dopo una prima chiacchierata vi mandiamo un preventivo chiaro: cosa facciamo, in quanto tempo e a che prezzo, prima di cominciare.',
                                                          'It depends on what you need. After a first chat we send you a clear quote: what we do, how long it takes and what it costs, before we start.')),
            (T('Quanto tempo ci vuole?', 'How long does it take?'), T('Lo scriviamo nel preventivo, prima di cominciare. Essentials è pensata per progetti mirati, con tempi contenuti.',
                                                                      'We put it in the quote, before we start. Essentials is designed for focused projects with short timelines.')),
            (T('Potremo aggiornare il sito da soli?', 'Can we update the site ourselves?'), T('Sì. Alla consegna vi lasciamo in grado di aggiornare contenuti e dati da soli.',
                                                                                             'Yes. At handover we leave you able to update content and data yourselves.')),
            (T('Possiamo partire da strumenti che usiamo già?', 'Can we start from tools we already use?'), T('Sì: possiamo anche solo collegare due strumenti che usate già, senza rifare tutto.',
                                                                                                             "Yes: we can even just connect two tools you already use, without redoing everything.")),
            (T('Che differenza c\'è con Enterprise?', "What's the difference with Enterprise?"), T('Essentials è per le piccole realtà: progetti mirati, con tempi e investimenti contenuti. Per progetti più grandi o integrati con i sistemi aziendali c\'è Cutting Knots Enterprise.',
                                                                                                 'Essentials is for small organisations: focused projects with limited time and investment. For larger projects, or ones integrated with company systems, there is Cutting Knots Enterprise.'))]

def page_small():
    title = T('Cutting Knots Essentials · Siti web e gestionali per piccole imprese', 'Cutting Knots Essentials · Websites and management tools for small businesses')
    desc = T('Siti web, e-commerce e piccoli gestionali su misura per negozi, studi professionali, associazioni e artigiani, con un preventivo chiaro prima di cominciare.',
             'Websites, online shops and small custom management tools for shops, professional practices, clubs and craft businesses, with a clear quote before we start.')
    offer = [(T('Siti web ed e-commerce', 'Websites and online shops'),
              T('Un sito che dice chiaramente chi siete e cosa offrite, si trova su Google e si legge bene dal telefono. Se vendete online, un negozio con catalogo, pagamenti e ordini.',
                'A site that says clearly who you are and what you offer, can be found on Google and reads well on a phone. If you sell online, a shop with catalogue, payments and orders.'),
              [T('Sito di presentazione, anche in più lingue', 'Presentation site, in more than one language if needed'), T('Negozio online con catalogo e pagamenti', 'Online shop with catalogue and payments'),
               T('Pagine veloci e trovabili su Google', 'Fast pages that Google can find'), T('Contenuti che aggiornate voi', 'Content you update yourselves')]),
             (T('Gestionali e piccole app', 'Management tools and small apps'),
              T('Prenotazioni, iscrizioni, soci, magazzino o turni in un unico strumento, al posto di fogli e messaggi. Si usa dal computer e dal telefono.',
                'Bookings, sign-ups, members, stock or shifts in one tool, instead of spreadsheets and messages. It works on computer and phone.'),
              [T('Prenotazioni e calendari', 'Bookings and calendars'), T('Iscrizioni e gestione dei soci', 'Sign-ups and member management'),
               T('Magazzino e ordini', 'Stock and orders'), T('Turni e presenze', 'Shifts and attendance')])]
    cards = ''.join(f'<li class="card ess"><h3>{a}</h3><p>{b}</p><ul class="ticks">{"".join(f"<li>{x}</li>" for x in c)}</ul></li>' for a, b, c in offer)
    who = [(T('Negozi e ristorazione', 'Shops and restaurants'), T('Sito con prodotti, menu e orari, prenotazioni dei tavoli, negozio online.', 'A site with products, menu and opening hours, table bookings, an online shop.')),
           (T('Studi professionali e servizi', 'Professional practices and services'), T('Sito che spiega i servizi, prenotazione degli appuntamenti, pratiche e scadenze in un unico posto.', 'A site that explains your services, appointment booking, cases and deadlines in one place.')),
           (T('Associazioni, club e impianti sportivi', 'Associations, clubs and sports facilities'), T('Iscrizioni e quote dei soci, prenotazione di campi e corsi, calendario degli eventi.', 'Member sign-ups and fees, court and class bookings, an events calendar.')),
           (T('Artigiani e piccole aziende produttive', 'Craft and small manufacturing businesses'), T('Sito con i lavori realizzati, richieste di preventivo online, magazzino e ordini.', 'A site showing your work, online quote requests, stock and orders.'))]
    steps_ = [(T('Ci raccontate', 'You tell us'), T('Cosa fate e cosa vi fa perdere più tempo.', 'What you do and what costs you the most time.')),
              (T('Preventivo chiaro', 'A clear quote'), T('Cosa facciamo, in quanto tempo e a che prezzo, prima di cominciare.', 'What we do, how long it takes and what it costs, before we start.')),
              (T('Realizziamo', 'We build it'), T('Con lo stesso metodo di Enterprise, in proporzione al progetto.', 'With the same method as Enterprise, sized to the project.')),
              (T('Siete autonomi', "You're independent"), T('Vi lasciamo in grado di aggiornare contenuti e dati da soli.', 'We leave you able to update content and data yourselves.'))]
    subj = 'Cutting Knots Essentials – ' + T('richiesta di preventivo', 'quote request')
    body = band('Cutting Knots Essentials', T('Il sito e gli strumenti giusti, anche per le <em>piccole</em> imprese.', 'The right website and tools, for <em>small</em> businesses too.'),
                T('Siti web, e-commerce e piccoli gestionali su misura, con tempi e investimenti contenuti: per togliere il nodo che vi fa perdere più tempo.',
                  'Websites, online shops and small custom management tools, with limited time and investment: to remove the knot that costs you the most time.'),
                f'<a class="btn btn-white" href="{u("contatti")}?s=essentials" data-ev="cta_essentials">{T("Chiedi un preventivo", "Ask for a quote")}</a><a class="btn btn-ghost" href="#per-chi">{T("Per chi è", "Who it is for")}</a>', 'small')
    body += f'''<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Cosa facciamo', 'What we do')}</p>
    <h2 class="h2">{T('Il sito che vi serve, e lo strumento per <em>gestire</em> il lavoro.', 'The site you need, and the tool to <em>run</em> the work.')}</h2>
    <ul class="grid g2">{cards}</ul>
  </div>
</section>
<section class="sec alt" id="per-chi">
  <div class="wrap stack">
    <p class="kicker">{T('Per chi', 'Who it is for')}</p>
    <h2 class="h2">{T('Piccole realtà, esigenze <em>concrete</em>.', 'Small organisations, <em>real</em> needs.')}</h2>
    <p class="lead">{T('Qualche esempio di cosa possiamo costruire, settore per settore.', 'A few examples of what we can build, sector by sector.')}</p>
    <ul class="grid g4">{''.join(f'<li class="card"><h3>{a}</h3><p>{b}</p></li>' for a, b in who)}</ul>
  </div>
</section>
<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Come lavoriamo', 'How we work')}</p>
    <h2 class="h2">{T('Semplice, dal primo messaggio alla <em>consegna</em>.', 'Simple, from first message to <em>handover</em>.')}</h2>
    {timeline([(a, b, '') for a, b in steps_], 't4')}
    <p class="note">{T('Per progetti più grandi o integrati con i sistemi aziendali, guardate', 'For larger projects, or ones integrated with company systems, see')} <a href="{u('enterprise')}">Cutting Knots Enterprise</a>.</p>
  </div>
</section>
''' + faq_block(small_faq(), T('Domande frequenti', 'Frequently asked questions'))
    url = f'{SITE}{u("small")}'
    g = webpage('small', title, desc) + [
        {"@type": "Service", "@id": f"{url}#service", "name": "Cutting Knots Essentials", "serviceType": T('Siti web, e-commerce e gestionali per piccole imprese', 'Websites, online shops and management tools for small businesses'),
         "description": desc, "provider": {"@id": f"{SITE}/#org"}, "areaServed": {"@type": "Country", "name": "Italia"}, "url": url,
         "audience": {"@type": "BusinessAudience", "audienceType": T('Piccole imprese', 'Small businesses')}},
        faq_ld(small_faq(), 'small')]
    ld = {"@context": "https://schema.org", "@graph": g}
    return head('small', title, desc, ld) + header('small') + '<main id="main" tabindex="-1">\n' + body + close(T('Raccontateci cosa vi <em>serve</em>.', 'Tell us what you <em>need</em>.'), T('Bastano due righe su cosa fate e cosa vorreste: vi rispondiamo entro due giorni lavorativi con le prime idee e i passi per arrivare al preventivo.', 'Two lines on what you do and what you would like are enough: we reply within two working days with first ideas and the steps to a quote.'), subj, T('Chiedi un preventivo', 'Ask for a quote')) + '</main>\n' + footer()

def team_note():
    return T('Le <strong>esperienze del team</strong> sono progetti realizzati dalle persone del team in precedenti realtà lavorative: non sono clienti né progetti commissionati a Cutting Knots. Le mostriamo perché raccontano cosa sappiamo fare.',
             'The <strong>team experience</strong> entries are projects delivered by people on our team in previous roles: they are not Cutting Knots clients or commissions. We show them because they tell you what we can do.')

def page_lavori():
    title = T('Lavori · prodotti ed esperienze · Cutting Knots', 'Work · products and experience · Cutting Knots')
    names = ', '.join(lt(w['title']) for w in works('prodotto'))
    desc = T(f'Prodotti di Cutting Knots ({names}) ed esperienze del team in manifattura, sanità, dati e AI: cosa fanno, a che punto sono, che risultati hanno dato.',
             f'Cutting Knots products ({names}) and team experience in manufacturing, healthcare, data and AI: what they do, where they stand, what they achieved.')
    items = works()
    # filters: every type in use, then the topics shared by at least two works
    counts = {}
    for w in items:
        for t in lt(w.get('tags')) or []:
            counts[t] = counts.get(t, 0) + 1
    svc_counts = [(sk, sum(sk in w.get('services', []) for w in items)) for sk in SERVICE_OF]
    svc_counts = [(sk, n) for sk, n in svc_counts if n]
    btn = lambda f, label, n, on=False: f'<button type="button" data-f="{esc(f)}" aria-pressed="{str(on).lower()}">{esc(label)} <small>{n}</small></button>'
    types = [k for k in TYPES if works(k)]
    filters = (btn('*', T('Tutti', 'All'), len(items), True)
               + ''.join(btn('type:' + k, T(*TYPES[k][1]), len(works(k))) for k in types)
               + '<span class="wk-sep" aria-hidden="true"></span>'
               + ''.join(btn('svc:' + sk, service_name(SERVICE_OF[sk]), n) for sk, n in svc_counts))
    body = band(T('Lavori', 'Our work'), T('Cosa abbiamo <em>costruito</em>.', 'What we have <em>built</em>.'),
                T('I nostri prodotti e i progetti che le persone del team hanno realizzato, raccontati per quello che sono: il problema, cosa è stato fatto, il risultato. Aprite una card per la storia completa.',
                  'Our products and the projects people on our team have delivered, told as they are: the problem, what was done, the result. Open a card for the full story.'), cls='small')
    body += f'''<section class="sec">
  <div class="wrap stack">
    <div class="wk-filters" role="group" aria-label="{T('Filtra i lavori', 'Filter the work')}" hidden>{filters}</div>
    <p class="sr" role="status" id="wk-count"></p>
    {work_cards(items, 'h2')}
    {f'<p class="subj">{team_note()}</p>' if works('team') else ''}
  </div>
</section>
'''
    g = webpage('lavori', title, desc) + [{"@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i, "url": f"{SITE}{work_path(w)}", "name": lt(w['title'])} for i, w in enumerate(items, 1)]}]
    ld = {"@context": "https://schema.org", "@graph": g}
    return head('lavori', title, desc, ld) + header('lavori') + '<main id="main" tabindex="-1">\n' + body + close() + '</main>\n' + footer()

def page_work(w):
    name = lt(w['title'])
    kind = type_label(w)
    title = f"{name} · {T('Lavori', 'Work')} · Cutting Knots"
    desc = lt(w.get('description')) or lt(w['summary'])
    paths = (work_path(w, 'it'), work_path(w, 'en'))
    cat = lt(w.get('category'))
    tags = lt(w.get('tags')) or []
    chips = f'<span class="wk-type t-{w["type"]}">{kind}</span>' + ''.join(f'<span>{esc(t)}</span>' for t in tags)
    if w.get('logo'):
        h2 = (f'<h2 class="wd-logo"><img src="{w["logo"]["light"]}" alt="" height="34" class="logo-ink"><img src="{w["logo"]["dark"]}" alt="" height="34" class="logo-ink-dark"><span class="sr">{esc(name)}</span></h2>')
    else:
        h2 = ''
    parts = []
    if w['type'] == 'prodotto':
        stg = ''.join(f'<li{" aria-current=\"step\"" if i + 1 == w["status"] else ""}>{s[0]}</li>' for i, s in enumerate(stages()))
        parts.append(f'<ol class="stages" aria-label="{T("Stato", "Status")}">{stg}</ol>')
    if w.get('sections'):
        parts.append('<dl>' + ''.join(f'<div><dt>{esc(lt(x["title"]))}</dt><dd>{esc(lt(x["text"]))}</dd></div>' for x in w['sections']) + '</dl>')
    if w.get('today'):
        parts.append(f'<div class="note"><strong>{T("Cosa puoi fare oggi", "What you can do today")}</strong> · {esc(lt(w["today"]))}</div>')
    if w.get('technologies'):
        parts.append(f'<div><p class="kicker" style="margin-bottom:8px">{T("Tecnologie", "Technologies")}</p><p class="wk-tags">' + ''.join(f'<span>{esc(lt(t))}</span>' for t in w['technologies']) + '</p></div>')
    if w.get('services'):
        parts.append(f'<p class="wd-svc">{T("Servizi collegati", "Related services")}: ' + ' · '.join(f'<a href="{u(SERVICE_OF[x])}">{service_name(SERVICE_OF[x])}</a>' for x in w['services']) + '</p>')
    if w.get('visibility') == 'anonimo':
        parts.append(f'<p class="subj">{T("Progetto descritto in forma anonima: cliente e dettagli riservati non sono indicati.", "Project described anonymously: the client and confidential details are not given.")}</p>')
    if w['type'] == 'team':
        parts.append(f'<p class="subj">{team_note()}</p>')
    cta = w.get('cta') or {}
    subj = lt(cta.get('subject')) or f"{name} – {T('richiesta informazioni', 'information request')}"
    acts = f'<a class="btn btn-ink" href="{mailto(subj)}">{esc(lt(cta.get("label")) or T("Chiedi informazioni", "Ask for information"))}</a>'
    if cta.get('url'):
        acts = f'<a class="btn btn-ink" href="{esc(cta["url"])}">{esc(lt(cta.get("label")))}</a>'
    if w.get('request'):
        acts = f'<a class="btn btn-ink" href="{u("software")}?p={w["id"]}">{T("Richiedi il software", "Request the software")} {ARROW}</a>' + acts.replace('btn-ink', 'btn-soft')
    side = [work_media(w, big=True)]
    if w.get('steps'):
        side.append('<ol class="iflow">' + ''.join(f'<li><b>{esc(lt(x["title"]))}</b><span>{esc(lt(x["text"]))}</span></li>' for x in w['steps']) + '</ol>')
    if w.get('metrics'):
        side.append('<div class="metrics">' + ''.join(f'<div><b>{esc(lt(x["value"]))}</b><span>{esc(lt(x["label"]))}</span></div>' for x in w['metrics']) + '</div>'
                    + (f'<p class="subj">{esc(lt(w["metrics_note"]))}</p>' if w.get('metrics_note') else ''))
    for g in w.get('gallery', []):
        side.append(f'<figure class="shot">{picture(g["src"], esc(lt(g.get("caption")) or ""), g.get("width", 1200), g.get("height", 800), ' loading="lazy"')}<figcaption>{esc(lt(g.get("caption")) or "")}</figcaption></figure>')
    if w.get('note'):
        side.append(f'<p class="subj">{esc(lt(w["note"]))}</p>')
    # other work: same type first, then the rest, three in all
    others = [x for x in works(w['type']) if x is not w] + [x for x in works() if x['type'] != w['type']]
    back = f'<a href="{u("lavori")}">{T("Lavori", "Work")}</a>'
    body = band(f'{back} · {kind}', esc(name), esc(lt(w['summary'])), cls='small')
    body += f'''<section class="sec" style="padding-top:24px">
  <div class="wrap">
    <article class="pd wd">
      <div class="stack" style="gap:14px">
        <p class="wk-tags">{chips}</p>
        {f'<p class="cat">{esc(cat)}</p>' if cat else ''}{h2}{f'<p class="former">{esc(lt(w["former"]))}</p>' if w.get('former') else ''}
        {''.join(parts)}
        <div class="acts">{acts}</div>
      </div>
      <div class="stack" style="gap:14px">{''.join(side)}</div>
    </article>
  </div>
</section>
<section class="sec alt">
  <div class="wrap stack">
    <h2 class="kicker">{T('Altri lavori', 'More work')}</h2>
    {work_cards(others[:3])}
    {more(u('lavori'), T('Tutti i lavori', 'All our work'))}
  </div>
</section>
'''
    url = f"{SITE}{paths[0 if L == 'it' else 1]}"
    g = [org(), {"@type": "WebPage", "@id": f"{url}#page", "url": url, "name": title, "description": desc, "inLanguage": L,
                 "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{url}#work"}},
         {"@type": "BreadcrumbList", "itemListElement": [
             {"@type": "ListItem", "position": 1, "name": "Cutting Knots", "item": f"{SITE}{u('home')}"},
             {"@type": "ListItem", "position": 2, "name": T('Lavori', 'Work'), "item": f"{SITE}{u('lavori')}"},
             {"@type": "ListItem", "position": 3, "name": name, "item": url}]}]
    item = {"@id": f"{url}#work", "name": name, "description": lt(w['summary']), "url": url}
    if w['type'] == 'prodotto':
        item.update({"@type": "SoftwareApplication", "applicationCategory": "BusinessApplication", "publisher": {"@id": f"{SITE}/#org"}})
    else:
        item.update({"@type": "CreativeWork", "creator": {"@id": f"{SITE}/#org"}})
    m = w['media']
    if m.get('poster'):
        item['image'] = f"{SITE}{m['poster']}"
    if m.get('video'):
        item['video'] = {"@type": "VideoObject", "name": name, "description": lt(w['summary']), "contentUrl": f"{SITE}{m['video']}",
                         "thumbnailUrl": f"{SITE}{m.get('poster') or '/og-image.png'}", "uploadDate": w.get('date', LASTMOD)}
    g.append(item)
    ld = {"@context": "https://schema.org", "@graph": g}
    alt = paths[1 if L == 'it' else 0]
    return head('lavori', title, desc, ld, paths=paths) + header('lavori', alt) + '<main id="main" tabindex="-1">\n' + body + close() + '</main>\n' + footer()

SKILL_ICONS = ['<path d="M8 6l-6 6 6 6M16 6l6 6-6 6"/>',
               '<rect x="5" y="5" width="14" height="14" rx="3"/><path d="M9 1v4M15 1v4M9 19v4M15 19v4M1 9h4M1 15h4M19 9h4M19 15h4"/><path d="M9.5 9.5h5v5h-5z"/>',
               '<rect x="2" y="3" width="8" height="8" rx="2"/><rect x="14" y="13" width="8" height="8" rx="2"/><path d="M6 11v4a2 2 0 0 0 2 2h6M18 13V9a2 2 0 0 0-2-2h-6"/>',
               '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>']

def page_chi():
    title = T('Chi siamo · Cutting Knots', 'About · Cutting Knots')
    desc = T('Cutting Knots è un team di sviluppatori, AI engineer, solution architect e ricercatori: troviamo i nodi nei processi delle aziende e li sciogliamo con software, AI e formazione.',
             'Cutting Knots is a team of developers, AI engineers, solution architects and researchers: we find the knots in company processes and untie them with software, AI and training.')
    facts = [(T('Cosa facciamo', 'What we do'), T('Software su misura, intelligenza artificiale, integrazioni tra sistemi e formazione', 'Custom software, artificial intelligence, system integration and training')),
             (T('Dove ha lavorato il team', 'Where our team has worked'), T('Automotive, automazione industriale, industria 4.0 e 5.0, sanità, eventi, ricerca, banca, finanza, servizi B2B e B2C', 'Automotive, industrial automation, Industry 4.0 and 5.0, healthcare, events, research, banking, finance, B2B and B2C services')),
             (T('Come lavoriamo', 'How we work'), T('Su un singolo progetto, o al vostro fianco nel tempo', 'On a single project, or alongside you over time'))]
    skills = [(T('Sviluppo software e low-code', 'Software and low-code development'), T('Applicazioni web, piattaforme e sviluppo low-code con Mendix.', 'Web applications, platforms and low-code development with Mendix.')),
              (T('Intelligenza artificiale', 'Artificial intelligence'), T('Agenti AI, LLM e RAG, analisi documentale, OCR e computer vision.', 'AI agents, LLMs and RAG, document analysis, OCR and computer vision.')),
              (T('Integrazione di sistemi', 'Systems integration'), T('Integrazione di ERP, PLM e sistemi aziendali, anche via API.', 'Integrating ERP, PLM and business systems, including via APIs.')),
              (T('Formazione', 'Training'), T("Percorsi pratici per usare l'AI nel lavoro di ogni giorno.", 'Hands-on paths to use AI in everyday work.'))]
    team = [(T('Profili che si completano', 'Profiles that fit together'), T('Senior developer, AI engineer, solution architect e ricercatori: chi progetta, chi sviluppa e chi studia le soluzioni lavora nello stesso team.', 'Senior developers, AI engineers, solution architects and researchers: the people who design, build and research solutions work in the same team.')),
            (T('Esperienza sul campo', 'Field experience'), T('Progetti concreti in settori molto diversi, dalla fabbrica al pronto soccorso, dalla ricerca alla banca.', 'Real projects in very different sectors, from the factory floor to the emergency room, from research to banking.')),
            (T('Un unico interlocutore', 'One point of contact'), T("Chi vi segue resta lo stesso dall'idea alla soluzione: niente passaggi di mano tra fornitori.", 'The person following you stays the same from idea to solution: no hand-offs between suppliers.'))]
    values = [(T('Prima il problema', 'The problem comes first'), T('Partiamo da cosa non funziona, non dalla tecnologia. Se esiste già una soluzione adatta, ve lo diciamo prima di sviluppare.', 'We start from what is not working, not from the technology. If a suitable solution already exists, we tell you before building anything.')),
              (T('Dire le cose come stanno', 'Saying how things are'), T('Per ogni prodotto dichiariamo lo stato reale, e ogni risultato lo riportiamo con il suo contesto.', 'For every product we state its real status, and every result comes with its context.')),
              (T('Lasciare autonomia', 'Leaving you independent'), T('Formiamo le persone e consegniamo strumenti che sapete gestire, invece di creare dipendenza.', 'We train people and hand over tools you can run yourselves, instead of creating dependence.')),
              (T('Misurare', 'Measuring'), T("Gli obiettivi si concordano all'inizio, e si misurano.", 'Goals are agreed at the start, and they are measured.'))]
    body = band(T('Chi siamo', 'About'), T('Il vostro reparto tecnologico <em>esterno</em>.', 'Your external technology <em>department</em>.'),
                T('Un team di sviluppatori, AI engineer, solution architect e ricercatori, al servizio delle aziende che vogliono lavorare meglio con la tecnologia, senza doversi costruire un reparto da zero.',
                  'A team of developers, AI engineers, solution architects and researchers, working for companies that want to work better with technology without building a department from scratch.'), cls='small')
    body += f"""<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Perché «Cutting Knots»', 'Why “Cutting Knots”')}</p>
    <h2 class="h2">{T('Il nome dice cosa <em>facciamo</em>.', 'The name says what we <em>do</em>.')}</h2>
    <p class="lead">{T("In ogni azienda ci sono dei nodi: un'attività fatta a mano da anni, due sistemi che non si parlano, dati sparsi in troppi posti. Il lavoro va avanti lo stesso, ma più lento e con più errori. Noi li cerchiamo e li tagliamo: con il software, con l'intelligenza artificiale e insegnando alle persone a usarla.",
                       "Every company has its knots: a task done by hand for years, two systems that don't talk, data scattered across too many places. Work still gets done, but more slowly and with more mistakes. We find those knots and cut them: with software, with artificial intelligence, and by teaching people to use it.")}</p>
    <p class="lead">{T('Lo facciamo con tre divisioni:', 'We do it through three divisions:')} <a href="{u('enterprise')}">Cutting Knots Enterprise</a> {T('progetta e realizza', 'designs and builds')}, <a href="{u('academy')}">Cutting Knots AI Academy</a> {T('forma', 'trains')}, <a href="{u('small')}">Cutting Knots Essentials</a> {T('segue le piccole imprese.', 'looks after small businesses.')}</p>
    <ul class="grid g3" style="margin-top:12px">{''.join(f'<li class="card"><p class="kicker">{a}</p><h3>{b}</h3></li>' for a, b in facts)}</ul>
  </div>
</section>
<section class="sec alt">
  <div class="wrap stack">
    <p class="kicker">{T('Il team', 'The team')}</p>
    <h2 class="h2">{T('Competenze diverse, un unico <em>team</em>.', 'Different skills, <em>one team</em>.')}</h2>
    <ul class="pillars three">{''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in team)}</ul>
    <div class="skills-wrap">
      <div><h3 class="sub-k" style="margin-top:0">{T('Cosa sappiamo fare', 'What we can do')}</h3>
        <p class="skills-lead">{T("Quattro competenze nello stesso team, per seguire un progetto dall'idea alla soluzione.", 'Four skills in the same team, to take a project from idea to solution.')}</p></div>
      <ul class="skills">{''.join(f'<li>{ico(i)}<div><h4>{a}</h4><p>{b}</p></div></li>' for i, (a, b) in zip(SKILL_ICONS, skills))}</ul>
    </div>
    {more(u('lavori'), T('Vedi i lavori del team', "See the team's work"))}
  </div>
</section>
<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Cosa ci guida', 'What guides us')}</p>
    <h2 class="h2">{T('Quattro regole che non <em>cambiamo</em>.', "Four rules we don't <em>bend</em>.")}</h2>
    <ul class="grid g4">{''.join(f'<li class="card"><h3>{a}</h3><p>{b}</p></li>' for a, b in values)}</ul>
  </div>
</section>
"""
    ld = {"@context": "https://schema.org", "@graph": webpage('chi', title, desc)}
    return head('chi', title, desc, ld) + header('chi') + '<main id="main" tabindex="-1">\n' + body + close() + '</main>\n' + footer()

def consent_field():
    return (f'<div class="sw-f"><label class="sw-r sw-consent"><input type="checkbox" name="consent" required> <span>{T("Ho letto l\'", "I have read the ")}'
            f'<a href="{u("privacy")}" target="_blank" rel="noopener">{T("informativa privacy", "privacy notice")}</a>{T(" e acconsento a essere ricontattato su questa richiesta.", " and agree to be contacted about this request.")}</span></label></div>')

def contact_form(options):
    opts = ''.join(f'<option data-k="{k}">{esc(o)}</option>' for k, o in options)
    return f'''<section class="sec">
  <div class="wrap sw">
    <form class="sw-form" id="ct-form" novalidate data-email="{EMAIL}">
      <div class="sw-row"><div class="sw-f"><label for="ct-n">{T('Nome e cognome', 'Full name')}</label><input id="ct-n" name="name" autocomplete="name" required></div>
        <div class="sw-f"><label for="ct-c">{T('Azienda', 'Company')}</label><input id="ct-c" name="company" autocomplete="organization" required></div></div>
      <div class="sw-f"><label for="ct-s">{T('Di cosa avete bisogno', 'What you need')}</label><select id="ct-s" name="service">{opts}</select></div>
      <div class="sw-f"><label for="ct-m">{T('Raccontateci il progetto', 'Tell us about the project')}</label><textarea id="ct-m" name="message" rows="6" required placeholder="{T("Cosa fate, dov'è il nodo, cosa vorreste ottenere. Tre righe bastano.", "What you do, where the knot is, what you'd like to achieve. Three lines are enough.")}"></textarea></div>
      {consent_field()}
      <p class="sw-err" id="ct-err" role="alert" hidden></p>
      <div class="acts"><button class="btn btn-ink" type="submit">{T('Prepara l\'email', 'Prepare the email')} {ARROW}</button></div>
      <p class="sw-done" id="ct-done" role="status" hidden></p>
      <noscript><p>{T('Scriveteci a', 'Write to')} <a href="mailto:{EMAIL}">{EMAIL}</a>.</p></noscript>
    </form>
    <div class="stack" style="gap:16px">
      <p class="kicker">{T('Scriveteci', 'Write to us')}</p>
      <p class="ct-mail mail">{EMAIL}</p>
      <div class="acts"><button class="btn btn-soft" type="button" data-copy="{EMAIL}">{T("Copia l'indirizzo", 'Copy the address')}</button></div>
      <p class="sr" role="status" id="copy-status"></p>
      <p>{T('Una persona del team vi risponde entro due giorni lavorativi.', 'A person from the team replies within two working days.')}</p>
      <p class="subj">{T("Il modulo non invia né salva nulla sul sito: prepara un'email nel vostro programma di posta, che inviate voi. L'indirizzo da cui scrivete è quello a cui rispondiamo.", "The form doesn't send or store anything on the site: it prepares an email in your mail app, which you send. We reply to the address you write from.")}</p>
    </div>
  </div>
</section>
'''

def page_contatti():
    title = T('Contatti · Cutting Knots', 'Contact · Cutting Knots')
    desc = T('Scriveteci per un progetto, un percorso di formazione AI, un sito per la vostra piccola impresa o uno dei nostri prodotti: info@cuttingknots.com. Rispondiamo entro due giorni lavorativi.',
             'Write to us about a project, an AI training path, a website for your small business or one of our products: info@cuttingknots.com. We reply within two working days.')
    svc_opts = ([(k[4:], service_name(k)) for k in SERVICE_KEYS] + [('academy', T('Formazione AI (AI Academy)', 'AI training (AI Academy)')), ('essentials', T('Piccola impresa: sito web o gestionale (Essentials)', 'Small business: website or management tool (Essentials)'))]
                + [(p['id'], p['name']) for p in products()] + [('altro', T('Altro', 'Other'))])
    what = [(T('Cosa fate', 'What you do'), T('Il settore, il reparto e quante persone sono coinvolte.', 'Your sector, the department and how many people are involved.')),
            (T("Dov'è il nodo", 'Where the knot is'), T('Il passaggio che richiede più tempo o crea più errori.', 'The step that takes the most time or causes the most errors.')),
            (T('Cosa vorreste', "What you'd like"), T('Come sarebbe la giornata se il problema non ci fosse più.', 'What the day would look like without the problem.'))]
    body = band(T('Contatti', 'Contact'), T('Partiamo dal vostro <em>nodo</em>.', "Let's start from your <em>knot</em>."),
                T('Raccontateci cosa fate e dove il lavoro si inceppa. Una persona del team vi risponde entro due giorni lavorativi.', 'Tell us what you do and where the work gets stuck. Someone from the team replies within two working days.'), cls='small')
    body += contact_form(svc_opts)
    body += f'''<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Cosa scriverci', 'What to tell us')}</p>
    <h2 class="h2">{T('Tre righe <em>bastano</em>.', 'Three lines are <em>enough</em>.')}</h2>
    <ul class="grid g3">{''.join(f'<li class="card"><h3>{a}</h3><p>{b}</p></li>' for a, b in what)}</ul>
    <p class="kicker" style="margin-top:20px">{T('Cosa succede dopo', 'What happens next')}</p>
    {timeline([(T('Ne parliamo', 'We talk'), T('Capiamo il problema e come lavorate oggi.', 'We understand the problem and how you work today.'), ''), (T('Cerchiamo la strada', 'We look for the way'), T('Una possibile soluzione, anche se è già sul mercato.', "A possible solution, even if it's already on the market."), ''), (T('Decidiamo insieme', 'We decide together'), T('Il primo passo, con obiettivi chiari.', 'The first step, with clear goals.'), '')], 't3')}
    <p>{T('Ci trovate anche su', 'You can also find us on')} <a href="{LINKEDIN}" rel="noopener">LinkedIn</a>.</p>
  </div>
</section>
'''
    ld = {"@context": "https://schema.org", "@graph": webpage('contatti', title, desc)}
    return head('contatti', title, desc, ld) + header('contatti') + '<main id="main" tabindex="-1">\n' + body + '</main>\n' + footer()

# ------------------------------------------------------------------ services (under Enterprise)
# Every claim here comes from the company presentation (v26) and the Solutions Portfolio (v16): problems, approaches,
# expected benefits, department examples, method and collaboration model. Examples link to content/lavori.
SERVICE_KEYS = ('svc-software', 'svc-ai', 'svc-integrazione', 'svc-consulenza')
SERVICE_OF = {'software': 'svc-software', 'ai': 'svc-ai', 'integrazione': 'svc-integrazione', 'consulenza': 'svc-consulenza'}

def service_name(key):
    return {'svc-software': T('Sviluppo software su misura', 'Custom software development'),
            'svc-ai': T('AI e automazione dei processi', 'AI and process automation'),
            'svc-integrazione': T('Integrazione di sistemi', 'System integration'),
            'svc-consulenza': T('Consulenza tecnologica e R&D', 'Technology consulting and R&D')}[key]

def service_short(key):
    return {'svc-software': T('Applicazioni, piattaforme e strumenti interni progettati sui vostri processi.', 'Applications, platforms and internal tools designed around your processes.'),
            'svc-ai': T('Documenti letti in automatico, assistenti e agenti AI, dati interrogabili in italiano.', 'Documents read automatically, AI assistants and agents, data you can query in plain language.'),
            'svc-integrazione': T('ERP, PLM e gestionali collegati, con dati allineati e niente doppi inserimenti.', 'ERP, PLM and business systems connected, with aligned data and no double entry.'),
            'svc-consulenza': T('Opportunità, fattibilità, prototipi e supporto tecnico, anche nel tempo.', 'Opportunities, feasibility, prototypes and technical support, also over time.')}[key]

SERVICE_ICONS = {'svc-software': '<rect x="3" y="4" width="18" height="14" rx="2"/><path d="M8 21h8M9 9l-2 2 2 2M15 9l2 2-2 2"/>',
                 'svc-ai': '<path d="M12 3v3M12 18v3M3 12h3M18 12h3"/><rect x="7" y="7" width="10" height="10" rx="2"/><path d="M10 12h4"/>',
                 'svc-integrazione': '<circle cx="6" cy="6" r="3"/><circle cx="18" cy="18" r="3"/><path d="M9 6h4a3 3 0 0 1 3 3v6"/>',
                 'svc-consulenza': '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>'}

def service_data(key):
    eur = T('Quanto costa?', 'How much does it cost?'), T('I progetti su misura sono su preventivo, dopo una prima analisi. Obiettivi, perimetro e risultati si concordano prima di iniziare.',
                                                          'Custom projects are quoted after a first analysis. Goals, scope and results are agreed before we start.')
    keep = T('Dobbiamo cambiare i sistemi che usiamo?', 'Do we have to replace the systems we use?'), T('No. Lavoriamo integrandoci con le risorse e i sistemi già presenti in azienda.',
                                                                                                     'No. We work alongside the people and systems you already have.')
    if key == 'svc-software':
        return dict(
            h1=T('Software costruito su come lavorate <em>davvero</em>.', 'Software built around the way you <em>actually</em> work.'),
            ph=T('Quando gli strumenti non stanno al <em>passo</em>.', "When your tools can't keep <em>up</em>."),
            lead=T("Applicazioni web, piattaforme e strumenti interni progettati intorno a come lavora l'azienda, e collegati ai sistemi che usate già.",
                   'Web applications, platforms and internal tools designed around how your company works, and connected to the systems you already use.'),
            what=T("Sviluppiamo applicazioni, piattaforme e strumenti per i reparti, dall'analisi dei processi fino all'avviamento e all'evoluzione. Prima di sviluppare valutiamo se esiste già una soluzione adatta: il software su misura ha senso quando gli strumenti pronti costringono a cambiare il modo di lavorare, o non si collegano al resto.",
                   "We build applications, platforms and tools for your departments, from process analysis through to go-live and evolution. Before building, we check whether a suitable solution already exists: custom software makes sense when off-the-shelf tools force you to change how you work, or don't connect to the rest."),
            deliver=[T('Analisi dei processi e dei requisiti', 'Analysis of processes and requirements'), T('Progettazione della soluzione', 'Solution design'),
                     T('Applicazioni web e strumenti interni', 'Web applications and internal tools'), T('Integrazione con i sistemi esistenti', 'Integration with existing systems'),
                     T('Avviamento, supporto ed evoluzione', 'Go-live, support and evolution')],
            problems=[(T('Processi gestiti con fogli di calcolo, email e passaggi a mano', 'Processes run on spreadsheets, emails and manual hand-offs'), T('Un\'applicazione che raccoglie dati e attività in un unico posto', 'An application that brings data and tasks into one place'), T('Meno errori, informazioni aggiornate per tutti', 'Fewer errors, up-to-date information for everyone')),
                      (T('Software pronti che non si adattano al vostro modo di lavorare', "Off-the-shelf software that doesn't fit how you work"), T('Strumenti progettati sui vostri processi', 'Tools designed around your processes'), T("Il software si adatta all'azienda, non il contrario", 'The software fits the company, not the other way round')),
                      (T('Più aree che lavorano sugli stessi dati', 'Several areas working on the same data'), T('Una piattaforma condivisa, con permessi per area', 'A shared platform with permissions per area'), T('Ognuno modifica la sua parte, tutti vedono lo stesso quadro', 'Everyone edits their part, everyone sees the same picture'))],
            faq=[(T('Meglio un software su misura o uno già pronto?', 'Custom software or off-the-shelf?'), T("Dipende dal processo. Prima di sviluppare valutiamo se esiste già una soluzione adatta e, se c'è, ve lo diciamo. Il su misura conviene quando gli strumenti pronti costringono a cambiare il modo di lavorare o non si collegano ai vostri sistemi.",
                                                                                                                       "It depends on the process. Before building, we check whether a suitable solution already exists, and if it does we tell you. Custom pays off when ready-made tools force you to change how you work or don't connect to your systems.")),
                 eur, keep,
                 (T('Cosa succede dopo il rilascio?', 'What happens after release?'), T("L'ultima fase del nostro metodo è l'evoluzione: supporto e miglioramento continuo, se vi serve.", 'The last phase of our method is evolution: support and continuous improvement, if you need it.'))],
            subj=T('Sviluppo software su misura – richiesta', 'Custom software development – enquiry'))
    if key == 'svc-ai':
        return dict(
            h1=T("L'intelligenza artificiale, dove fa risparmiare <em>tempo</em>.", 'Artificial intelligence, where it saves <em>time</em>.'),
            ph=T('Dove si perde <em>tempo</em> oggi.', 'Where time gets <em>lost</em> today.'),
            lead=T('Documenti letti in automatico, assistenti e agenti AI per i reparti, dati interrogabili in linguaggio comune. Partendo dal problema, non dalla tecnologia.',
                   'Documents read automatically, AI assistants and agents for each department, data you can query in plain language. Starting from the problem, not the technology.'),
            what=T("Individuiamo le attività ripetitive o lente e sviluppiamo applicazioni AI e automazioni per alleggerirle: lettura automatica di documenti, assistenti che rispondono su regole interne, agenti che svolgono passaggi al posto delle persone, telecamere che misurano la produzione. L'AI è uno strumento, non l'obiettivo.",
                   'We find repetitive or slow tasks and build AI applications and automations to lighten them: documents read automatically, assistants that answer on internal rules, agents that carry out steps for people, cameras that measure production. AI is a tool, not the goal.'),
            deliver=[T('Mappa delle attività automatizzabili', 'Map of the tasks worth automating'), T('Automazione documentale con OCR e AI', 'Document automation with OCR and AI'),
                     T('Assistenti e agenti AI su misura per il reparto', 'AI assistants and agents built for the department'), T('Dati interrogabili con domande in italiano', 'Data you can query in plain language'),
                     T('Computer vision e indicatori di produzione', 'Computer vision and production indicators')],
            problems=[(T('Informazioni disperse e documenti difficili da gestire', 'Scattered information and hard-to-manage documents'), T('Knowledge base, analisi documentale, interrogazione dei dati', 'Knowledge base, document analysis, data querying'), T('Informazioni trovate in pochi secondi, meno tempo perso a cercare', 'Information found in seconds, less time lost searching')),
                      (T('Attività manuali e ripetitive', 'Manual, repetitive work'), T('Workflow, automazioni e agenti AI', 'Workflows, automations and AI agents'), T('Meno lavoro manuale, processi più efficienti', 'Less manual work, more efficient processes')),
                      (T('Fatture, ordini e documenti registrati a mano', 'Invoices, orders and documents recorded by hand'), T('Estrazione automatica dei dati con OCR e AI, controllo e riconciliazione', 'Automatic data extraction with OCR and AI, checks and reconciliation'), T('Meno inserimenti manuali ed errori', 'Fewer manual entries and errors')),
                      (T('Processi difficili da misurare', 'Processes that are hard to measure'), T('Computer vision, analisi dati, KPI', 'Computer vision, data analysis, KPIs'), T('Indicatori affidabili su cui prendere decisioni', 'Reliable indicators to base decisions on'))],
            depts=True,
            faq=[(T('Da dove si parte?', 'Where do we start?'), T("Dall'analisi delle attività e delle criticità del reparto: il primo risultato è una mappa delle opportunità, con le priorità.", "From an analysis of the department's tasks and pain points: the first result is a map of opportunities, with priorities.")),
                 (T('Serve un team tecnico interno?', 'Do we need an in-house tech team?'), T('No. Possiamo intervenire su un singolo progetto o affiancarvi nel tempo, integrandoci con le persone e i sistemi già presenti.',
                                                                                         'No. We can step in on a single project or stand beside you over time, working with the people and systems already in place.')),
                 eur, keep],
            subj=T('AI e automazione – richiesta', 'AI and automation – enquiry'))
    if key == 'svc-integrazione':
        return dict(
            h1=T('Fate lavorare insieme i vostri <em>sistemi</em>.', 'Make your business systems work <em>together</em>.'),
            ph=T('I segnali che i sistemi non si <em>parlano</em>.', "Signs your systems aren't <em>talking</em>."),
            lead=T('Colleghiamo ERP, PLM, gestionali e applicazioni con flussi di dati automatici: niente più doppi inserimenti né dati disallineati.',
                   'We connect ERP, PLM, business systems and applications with automatic data flows: no more double entry or mismatched data.'),
            what=T("Quando i dati vivono in sistemi separati, qualcuno li riallinea a mano. Progettiamo collegamenti tra i sistemi, tramite API e scambi di dati automatici, e centralizziamo i dati perché ogni informazione si inserisca una volta sola e arrivi dove serve. Il team lo ha già fatto collegando SAP e Teamcenter in ambito automotive.",
                   'When data lives in separate systems, someone realigns it by hand. We design links between systems, through APIs and automatic data exchange, and centralise data so each piece of information is entered once and reaches where it is needed. The team has done it before, connecting SAP and Teamcenter in automotive.'),
            deliver=[T('Analisi dei sistemi e dei flussi di dati', 'Analysis of systems and data flows'), T('Collegamenti tramite API e scambi automatici', 'Links through APIs and automatic exchange'),
                     T('Centralizzazione dei dati', 'Data centralisation'), T('Conversione dei dati in formati e standard comuni', 'Data conversion to shared formats and standards'),
                     T('Avviamento, supporto ed evoluzione', 'Go-live, support and evolution')],
            problems=[(T('Sistemi che non dialogano', "Systems that don't talk"), T('Integrazione e centralizzazione dei dati (ERP, PLM, API)', 'Data integration and centralisation (ERP, PLM, APIs)'), T('Dati allineati e nessuna discrepanza tra i sistemi', 'Aligned data and no mismatches between systems')),
                      (T('ERP, PLM e gestionali che non si parlano', "ERP, PLM and business systems that don't talk"), T('Integrazione e flussi di dati automatici tra i sistemi', 'Integration and automatic data flows between systems'), T('Dati allineati, niente doppi inserimenti', 'Aligned data, no double entry'))],
            faq=[(T('Con quali sistemi lavorate?', 'Which systems do you work with?'), T('Il team ha esperienza con ERP (SAP), PLM (Teamcenter), database SQL e API. Per altri sistemi verifichiamo la fattibilità nella fase di analisi.',
                                                                                     'The team has experience with ERP (SAP), PLM (Teamcenter), SQL databases and APIs. For other systems we check feasibility during the analysis.')),
                 keep, eur],
            subj=T('Integrazione di sistemi – richiesta', 'System integration – enquiry'))
    return dict(
        h1=T('Decidere cosa fare, <em>prima</em> di farlo.', 'Decide what to do <em>before</em> you do it.'),
        ph=T('Quando serve uno sguardo <em>esterno</em>.', 'When you need an <em>outside</em> view.'),
        lead=T('Valutazione delle opportunità, studi di fattibilità, prototipi e supporto tecnico: per un singolo progetto o come partnership continuativa.',
               'Opportunity assessment, feasibility studies, prototypes and technical support: for a single project or as an ongoing partnership.'),
        what=T("Vi aiutiamo a capire dove la tecnologia porta valore e in che ordine intervenire. Si può partire da un pacchetto di consulenza con obiettivi e risultati definiti; nel tempo Cutting Knots può diventare un'estensione delle vostre capacità tecnologiche interne, con valutazione delle opportunità, studi di fattibilità, prototipi e supporto tecnico.",
               'We help you see where technology adds value and in what order to act. You can start with a consulting package with defined goals and results; over time Cutting Knots can become an extension of your in-house technology capabilities, with opportunity assessment, feasibility studies, prototypes and technical support.'),
        deliver=[T('Mappa delle opportunità', 'Map of opportunities'), T('Analisi di fattibilità e priorità', 'Feasibility and priorities'), T('Piano di intervento', 'Delivery plan'),
                 T('Prototipi', 'Prototypes'), T('Supporto tecnico e R&D continuativi', 'Ongoing technical support and R&D')],
        problems=[(T('Non è chiaro da dove partire con AI e digitalizzazione', 'No clear place to start with AI and digitalisation'), T('Analisi dei processi e mappa delle opportunità', 'Process analysis and a map of opportunities'), T('Priorità chiare, con obiettivi misurabili', 'Clear priorities, with measurable goals')),
                  (T("Un'idea da verificare prima di investire", 'An idea to test before investing'), T('Studio di fattibilità e prototipo', 'Feasibility study and prototype'), T('Decisioni basate su prove, non su supposizioni', 'Decisions based on evidence, not guesses')),
                  (T('Competenze tecniche interne limitate', 'Limited in-house technical skills'), T('Partnership continuativa di tecnologia, ricerca e sviluppo', 'Ongoing technology, research and development partnership'), T('Un reparto tecnologico esterno, senza assumerlo', 'An external technology department, without hiring one'))],
        faq=[(T('Possiamo partire con un solo progetto?', 'Can we start with a single project?'), T('Sì. Si parte da un progetto o da un pacchetto di consulenza con obiettivi e risultati definiti; se funziona, si cresce insieme.', 'Yes. You start with one project or a consulting package with defined goals and results; if it works, we grow together.')),
             (T('Cosa resta in mano a noi?', 'What do we keep?'), T('A ogni fase un risultato concreto: la mappa delle opportunità, le soluzioni prioritarie, il piano di intervento, e poi i prototipi.', 'A concrete result at every phase: the map of opportunities, the priority solutions, the delivery plan, then the prototypes.')),
             eur],
        subj=T('Consulenza tecnologica – richiesta', 'Technology consulting – enquiry'))

def service_dept_examples():
    return [(T('Amministrazione e finanza', 'Finance and administration'), T('Fatture e documenti registrati in automatico', 'Invoices and documents recorded automatically')),
            (T('Risorse umane', 'Human resources'), T('Assistente che risponde ai dipendenti su regole interne e contratti', 'An assistant that answers staff on internal rules and contracts')),
            (T('IT e sistemi informativi', 'IT and information systems'), T('Assistente che smista e risolve le richieste di supporto interno', 'An assistant that routes and resolves internal support requests')),
            (T('Ufficio tecnico', 'Engineering'), T("Ricerca intelligente nell'archivio di disegni e progetti", 'Smart search across drawings and past projects')),
            (T('Commerciale', 'Sales'), T('Preparazione automatica delle offerte', 'Quotes prepared automatically')),
            (T('Acquisti', 'Purchasing'), T('Lettura automatica di ordini e conferme d\'ordine', 'Orders and confirmations read automatically')),
            (T('Produzione', 'Production'), T('Telecamere che misurano cicli e fermi di linea', 'Cameras that measure line cycles and stops')),
            (T('Logistica e magazzino', 'Logistics and warehouse'), T('Previsione della domanda per ottimizzare i riordini', 'Demand forecasting to optimise reorders'))]

def services_block(cls='sec', exclude=None, heading=None):
    items = ''.join(f'<li class="card svc"><span class="ico" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{SERVICE_ICONS[k]}</svg></span><h3>{service_name(k)}</h3><p>{service_short(k)}</p>{more(u(k), T("Scopri", "Explore"))}</li>'
                    for k in SERVICE_KEYS if k != exclude)
    return f'''<section class="{cls}" id="servizi">
  <div class="wrap stack">
    <p class="kicker">{T('Cutting Knots Enterprise · servizi', 'Cutting Knots Enterprise · services')}</p>
    <h2 class="h2">{heading or T('Cosa possiamo fare per la vostra <em>azienda</em>.', 'What we can do for your <em>company</em>.')}</h2>
    <ul class="grid g3 svcs">{items}</ul>
  </div>
</section>
'''

def page_service(key):
    d = service_data(key)
    name = service_name(key)
    title = f'{name} · Cutting Knots'
    desc = re.sub('<[^>]+>', '', d['lead'])
    examples = [w for w in works() if key in [SERVICE_OF.get(s) for s in w.get('services', [])]]
    rows = ''.join(f'<li class="prow"><div><span>{T("Problema", "Problem")}</span>{a}</div><div><span>{T("Possibile intervento", "Possible approach")}</span>{b}</div><div><span>{T("Beneficio atteso", "Expected benefit")}</span>{c}</div></li>' for a, b, c in d['problems'])
    body = band(f'<a href="{u("enterprise")}">Cutting Knots Enterprise</a> · {T("Servizi", "Services")}', d['h1'], d['lead'],
                f'<a class="btn btn-white" href="{mailto(d["subj"])}" data-ev="cta_email">{T("Parliamo del vostro progetto", "Let’s talk about your project")}</a><a class="btn btn-ghost" href="#esempi">{T("Vedi gli esempi", "See examples")}</a>' if examples else
                f'<a class="btn btn-white" href="{mailto(d["subj"])}" data-ev="cta_email">{T("Parliamo del vostro progetto", "Let’s talk about your project")}</a>', cls='small')
    body += f'''<section class="sec">
  <div class="wrap svc-intro">
    <div class="stack" style="gap:16px"><p class="kicker">{T('Di cosa si tratta', 'What it is')}</p><h2 class="h2">{name}</h2><p class="lead">{d['what']}</p></div>
    <div class="card"><h3>{T('Cosa realizziamo', 'What we deliver')}</h3><ul class="ticks">{''.join(f'<li>{x}</li>' for x in d['deliver'])}</ul></div>
  </div>
</section>
<section class="sec alt">
  <div class="wrap stack">
    <p class="kicker">{T('Problemi che risolve', 'Problems it solves')}</p>
    <h2 class="h2">{d['ph']}</h2>
    <ul class="ptable">{rows}</ul>
  </div>
</section>
'''
    if d.get('depts'):
        body += f'''<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Per chi', 'Who it is for')}</p>
    <h2 class="h2">{T('Ogni reparto ha processi da <em>migliorare</em>.', 'Every department has processes to <em>improve</em>.')}</h2>
    <p class="lead">{T('Esempi di ciò che possiamo costruire su misura: soluzioni da progettare insieme, non prodotti a catalogo.', 'Examples of what we can build to measure: solutions designed together, not catalogue products.')}</p>
    <ul class="grid g4">{''.join(f'<li class="card"><h3>{a}</h3><p>{b}</p></li>' for a, b in service_dept_examples())}</ul>
  </div>
</section>
'''
    if examples:
        body += f'''<section class="sec{'' if d.get('depts') else ''}" id="esempi">
  <div class="wrap stack">
    <p class="kicker">{T('Esempi', 'Examples')}</p>
    <h2 class="h2">{T('Esempi dai nostri <em>lavori</em>.', 'Examples from our <em>work</em>.')}</h2>
    {work_cards(examples)}
    <p class="subj">{T('I prodotti sono di Cutting Knots; le esperienze del team sono progetti realizzati dalle persone del team in precedenti realtà lavorative.', 'Products belong to Cutting Knots; team experience entries are projects delivered by people on our team in previous roles.')}</p>
  </div>
</section>
'''
    body += method_block('sec alt') + faq_block(d['faq'], T('Domande frequenti', 'Frequently asked questions'))
    body += services_block('sec alt', exclude=key, heading=T('Altri servizi', 'Other services'))
    body += close(subj=d['subj'])
    g = webpage(key, title, desc, crumbs=False) + [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Cutting Knots", "item": f"{SITE}{u('home')}"},
            {"@type": "ListItem", "position": 2, "name": "Enterprise", "item": f"{SITE}{u('enterprise')}"},
            {"@type": "ListItem", "position": 3, "name": name, "item": f"{SITE}{u(key)}"}]},
        {"@type": "Service", "@id": f"{SITE}{u(key)}#service", "name": name, "description": desc, "serviceType": name, "provider": {"@id": f"{SITE}/#org"},
         "areaServed": {"@type": "Country", "name": "Italia"}, "url": f"{SITE}{u(key)}"},
        faq_ld(d['faq'], key)]
    ld = {"@context": "https://schema.org", "@graph": g}
    return head(key, title, desc, ld) + header(key) + '<main id="main" tabindex="-1">\n' + body + '</main>\n' + footer()

def requestable():
    return [w for w in works('prodotto') if w.get('request')] or works('prodotto')

def page_software():
    title = T('Richiedi il software · Cutting Knots', 'Request the software · Cutting Knots')
    names = ', '.join(lt(w['title']) for w in requestable())
    desc = T(f'Richiedete {names}: con una licenza vi mandiamo il programma, altrimenti organizziamo una prova. Rispondiamo entro due giorni lavorativi.',
             f'Request {names}: with a licence we send you the program, otherwise we set up a trial. We reply within two working days.')
    opts = ''.join(f'<option value="{w["id"]}">{esc(lt(w["title"]))}</option>' for w in requestable())
    steps = [(T('Compilate il modulo', 'Fill in the form'), T('Si apre la vostra email già scritta: la inviate voi.', 'Your email opens already written: you send it.'), ''),
             (T('Controlliamo', 'We check'), T('Con una licenza verifichiamo che sia attiva; senza, capiamo cosa vi serve.', 'With a licence we check it is active; without one, we find out what you need.'), ''),
             (T('Vi rispondiamo', 'We reply'), T('Entro due giorni lavorativi, con il programma o con una proposta di prova.', 'Within two working days, with the program or a trial proposal.'), '')]
    body = band(T('Software', 'Software'), T('Richiedete il <em>software</em>.', 'Request the <em>software</em>.'),
                T('Non mettiamo i programmi in download libero: li mandiamo a chi ha una licenza, oppure organizziamo una prova se volete capire se fa per voi.',
                  "We don't offer our programs as open downloads: we send them to licence holders, or set up a trial if you want to see whether it fits."), cls='small')
    body += f'''<section class="sec">
  <div class="wrap sw">
    <form class="sw-form" id="sw-form" novalidate data-email="{EMAIL}">
      <div class="sw-f"><label for="sw-p">{T('Prodotto', 'Product')}</label><select id="sw-p" name="product" required>{opts}</select></div>
      <fieldset class="sw-f"><legend>{T('Cosa vi serve', 'What you need')}</legend>
        <label class="sw-r"><input type="radio" name="mode" value="licence" checked> {T('Ho già una licenza', 'I already have a licence')}</label>
        <label class="sw-r"><input type="radio" name="mode" value="trial"> {T('Vorrei provarlo o saperne di più', "I'd like to try it or know more")}</label></fieldset>
      <div class="sw-f" id="sw-key-f"><label for="sw-key">{T('Codice di licenza', 'Licence key')}</label><input id="sw-key" name="key" autocomplete="off" spellcheck="false" required>
        <small>{T("Lo trovate nell'email con cui vi abbiamo mandato la licenza.", 'You will find it in the email we sent with the licence.')}</small></div>
      <div class="sw-row"><div class="sw-f"><label for="sw-n">{T('Nome e cognome', 'Full name')}</label><input id="sw-n" name="name" autocomplete="name" required></div>
        <div class="sw-f"><label for="sw-c">{T('Azienda', 'Company')}</label><input id="sw-c" name="company" autocomplete="organization" required></div></div>
      <div class="sw-f"><label for="sw-m">{T('Note', 'Notes')} <small>({T('facoltative', 'optional')})</small></label><textarea id="sw-m" name="notes" rows="4" placeholder="{T('Per esempio: quante postazioni, che file usate, quando vi serve.', 'For example: how many seats, which files you use, when you need it.')}"></textarea></div>
      {consent_field()}
      <p class="sw-err" id="sw-err" role="alert" hidden></p>
      <div class="acts"><button class="btn btn-ink" type="submit">{T('Prepara la richiesta', 'Prepare the request')} {ARROW}</button></div>
      <p class="sw-done" id="sw-done" role="status" hidden></p>
      <noscript><p>{T('Scriveteci a', 'Write to')} <a href="mailto:{EMAIL}">{EMAIL}</a> {T("con prodotto, codice di licenza (se lo avete), nome e azienda.", 'with the product, your licence key (if you have one), name and company.')}</p></noscript>
    </form>
    <div class="stack" style="gap:16px">
      <p class="kicker">{T('Come funziona', 'How it works')}</p>
      <ol class="sw-steps">{''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b, _ in steps)}</ol>
      <p class="subj">{T('Non salviamo nulla sul sito: la richiesta parte dalla vostra email e arriva a', 'Nothing is stored on the site: the request leaves from your email and reaches')} <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
    </div>
  </div>
</section>
'''
    ld = {"@context": "https://schema.org", "@graph": webpage('software', title, desc)}
    return head('software', title, desc, ld) + header('software') + '<main id="main" tabindex="-1">\n' + body + '</main>\n' + footer()

def page_privacy():
    title = T('Informativa privacy · Cutting Knots', 'Privacy notice · Cutting Knots')
    desc = T('Come Cutting Knots tratta i dati di chi visita cuttingknots.com e di chi ci scrive: niente cookie di profilazione, statistiche anonime, dati usati solo per rispondere.',
             'How Cutting Knots handles the data of visitors to cuttingknots.com and of people who write to us: no profiling cookies, anonymous statistics, data used only to reply.')
    secs = [
        (T('Chi tratta i dati', 'Who handles the data'), T(f'Il titolare del trattamento è Cutting Knots. Per qualsiasi domanda sui vostri dati scriveteci a <a href="mailto:{EMAIL}">{EMAIL}</a>.',
                                                               f'The data controller is Cutting Knots. For any question about your data, write to <a href="mailto:{EMAIL}">{EMAIL}</a>.')),
        (T('Quando ci scrivete', 'When you write to us'), T("I moduli del sito (contatti e richiesta del software) non inviano e non salvano nulla: preparano un'email nel vostro programma di posta, che inviate voi. Usiamo i dati contenuti nell'email (nome, azienda, indirizzo, testo ed eventuale codice di licenza) solo per rispondere alla richiesta e gestire il rapporto che ne segue. La base giuridica è la vostra richiesta. Conserviamo le email per il tempo necessario a gestirla e agli obblighi di legge.",
                                                            "The site's forms (contact and software request) don't send or store anything: they prepare an email in your mail app, which you send. We use the data in the email (name, company, address, text and any licence key) only to answer the request and manage the relationship that follows. The legal basis is your request. We keep emails for as long as needed to handle it and to meet legal obligations.")),
        (T('Statistiche delle visite', 'Visit statistics'), T('Per capire quali pagine sono utili usiamo Vercel Web Analytics, che conta le visite in forma aggregata senza cookie e senza identificare chi visita il sito. Non usiamo cookie di profilazione né strumenti pubblicitari.',
                                                              "To understand which pages are useful we use Vercel Web Analytics, which counts visits in aggregate form without cookies and without identifying visitors. We use no profiling cookies or advertising tools.")),
        (T('Cookie e memoria del browser', 'Cookies and browser storage'), T('Il sito non usa cookie. Salva nel vostro browser solo la scelta del tema (chiaro o scuro) e i progressi del gioco nascosto, che restano sul vostro dispositivo.',
                                                                              "The site uses no cookies. It only keeps your theme choice (light or dark) and the progress of the hidden game in your browser, on your device.")),
        (T('Hosting', 'Hosting'), T("Il sito è ospitato da Vercel Inc., che per far funzionare il servizio tratta dati tecnici come l'indirizzo IP nei registri del server. Font e immagini sono serviti dal sito stesso, senza richieste a Google o ad altri servizi.",
                                    'The site is hosted by Vercel Inc., which processes technical data such as IP addresses in server logs to run the service. Fonts and images are served by the site itself, with no requests to Google or other services.')),
        (T('I vostri diritti', 'Your rights'), T(f'Potete chiedere in ogni momento di accedere ai vostri dati, correggerli, cancellarli o limitarne il trattamento, e opporvi, scrivendo a <a href="mailto:{EMAIL}">{EMAIL}</a>. Potete anche presentare reclamo al Garante per la protezione dei dati personali.',
                                                 f'You can ask at any time to access, correct, delete or restrict the processing of your data, or object to it, by writing to <a href="mailto:{EMAIL}">{EMAIL}</a>. You can also lodge a complaint with the Italian data protection authority (Garante per la protezione dei dati personali).'))]
    body = band(T('Privacy', 'Privacy'), T('Informativa <em>privacy</em>.', 'Privacy <em>notice</em>.'), T('Cosa succede ai vostri dati quando visitate il sito o ci scrivete. In breve: poco, e solo per rispondervi.', 'What happens to your data when you visit the site or write to us. In short: little, and only to reply to you.'), cls='small')
    body += '<section class="sec"><div class="wrap prose-narrow">' + ''.join(f'<h2>{a}</h2><p>{b}</p>' for a, b in secs) + f'<p class="subj">{T("Ultimo aggiornamento", "Last updated")}: {fmt_day(LASTMOD)}</p></div></section>\n'
    ld = {"@context": "https://schema.org", "@graph": webpage('privacy', title, desc)}
    return head('privacy', title, desc, ld) + header('privacy') + '<main id="main" tabindex="-1">\n' + body + '</main>\n' + footer()

def fmt_day(iso):
    y, m, d = iso[:10].split('-')
    mi = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre']
    me = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    return f'{int(d)} {mi[int(m) - 1]} {y}' if L == 'it' else f'{int(d)} {me[int(m) - 1]} {y}'

def page_404():
    global L
    L = 'it'
    title = 'Cutting Knots · Pagina non trovata'
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title}
    h = head('home', title, 'La pagina che cerchi non c\'è.', ld).replace(f'<link rel="canonical" href="{SITE}/">\n', '').replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">')
    body = band('404', 'Questo nodo <em>non esiste</em>.', 'La pagina che cerchi non c\'è. <span lang="en">This page doesn\'t exist.</span>',
                '<a class="btn btn-white" href="/">Torna alla home</a><a class="btn btn-ghost" href="/en" lang="en">English site</a>')
    return h + header('home') + '<main id="main" tabindex="-1">\n' + body + '</main>\n' + footer()

ORION_ART = '''<svg class="orion-art" viewBox="0 0 320 200" role="img" aria-label="{alt}"><g fill="none" stroke="#5B6670" stroke-width="1.5"><path d="M70 60 L160 100 L250 55 M160 100 L110 160 M160 100 L230 150 M70 60 L110 160 M250 55 L230 150"/></g><g fill="#9AA4AE"><circle cx="70" cy="60" r="9"/><circle cx="250" cy="55" r="9"/><circle cx="110" cy="160" r="9"/><circle cx="230" cy="150" r="9"/></g><circle cx="160" cy="100" r="16" fill="#FD3F03"/><circle cx="160" cy="100" r="28" fill="none" stroke="#FD3F03" stroke-opacity=".35" stroke-width="1.5"/></svg>'''

def prod_fig(p, cls=''):
    if p.get('art'):
        return f'<figure class="{cls} art">{ORION_ART.format(alt=esc(p["alt"]))}<figcaption>{esc(p["cap"])}</figcaption></figure>'
    return (f'<figure class="{cls}"><img src="{p["img"]}" alt="{esc(p["alt"])}" width="{p["w"]}" height="{p["h"]}" loading="lazy"'
            + (' style="object-fit:contain;background:#262626"' if p.get('contain') else '') + f'><figcaption>{esc(p["cap"])}</figcaption></figure>')

def timeline(items, cls=''):
    return f'<ol class="timeline {cls}">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p>' + (f'<p class="res"><span>{T("Risultato", "Result")}</span>{c}</p>' if c else '') + '</li>' for a, b, c in items) + '</ol>'

def depts_block(cls='sec'):
    D = [(T('Amministrazione e finanza', 'Finance and administration'), T('Fatture e documenti registrati in automatico', 'Invoices and documents recorded automatically'), T('Riconciliazione bancaria e controllo scadenze con avvisi automatici', 'Bank reconciliation and deadline checks with automatic alerts')),
         (T('Risorse umane', 'Human resources'), T('Assistente che risponde ai dipendenti su regole interne e contratti', 'An assistant that answers employees on internal rules and contracts'), T('Percorsi di inserimento per i nuovi assunti', 'Onboarding paths for new hires')),
         (T('IT e sistemi informativi', 'IT and information systems'), T('Dati aziendali interrogati con domande in italiano', 'Company data queried with questions in plain language'), T('Assistente che smista e risolve in automatico le richieste di supporto interno', 'An assistant that routes and resolves internal support requests')),
         (T('Ufficio tecnico e ingegneria', 'Engineering'), T('Disegni 2D generati da modelli 3D', '2D drawings generated from 3D models'), T("Ricerca intelligente nell'archivio di disegni, specifiche e progetti storici", 'Smart search across drawings, specifications and past projects')),
         (T('Produzione', 'Production'), T('Telecamere che misurano cicli e fermi di linea', 'Cameras that measure cycles and line stops'), T('Controllo qualità visivo per rilevare difetti sulla linea', 'Visual quality control to spot defects on the line')),
         (T('Commerciale e marketing', 'Sales and marketing'), T('Preparazione automatica delle offerte', 'Automatic preparation of quotes'), T('Analisi di clienti e trattative per capire quali opportunità seguire', 'Analysis of clients and deals to decide which opportunities to pursue')),
         (T('Acquisti', 'Purchasing'), T('Confronto automatico delle offerte dei fornitori', 'Automatic comparison of supplier offers'), T('Lettura automatica di ordini e conferme per verificare prezzi e date', 'Automatic reading of orders and confirmations to check prices and dates')),
         (T('Logistica e magazzino', 'Logistics and warehouse'), T('Monitoraggio di scorte e flussi logistici', 'Monitoring stock and logistics flows'), T('Previsione della domanda per ottimizzare riordini e magazzino', 'Demand forecasting to optimise reorders and stock'))]
    cards = ''.join(f'<li class="dept"><h3>{a}</h3><ul class="ticks"><li>{b}</li><li>{c}</li></ul></li>' for a, b, c in D)
    return f'''<section class="{cls}" id="reparti">
  <div class="wrap stack">
    <p class="kicker">{T('I nodi', 'The knots')}</p>
    <h2 class="h2">{T('Ogni azienda ha i suoi <em>nodi</em>.', 'Every company has its <em>knots</em>.')}</h2>
    <p class="lead">{T("Un'attività fatta a mano da anni. Due sistemi che non si parlano. Informazioni che esistono, ma che nessuno trova quando servono. È lì che il lavoro rallenta, ed è lì che interveniamo. Qualche esempio, reparto per reparto: soluzioni da progettare con voi, non prodotti a catalogo.",
                       "A task done by hand for years. Two systems that don't talk to each other. Information that exists but that nobody can find when it's needed. That's where work slows down, and that's where we step in. A few examples, department by department: solutions designed with you, not catalogue products.")}</p>
    <ul class="depts">{cards}</ul>
  </div>
</section>
'''

def cases_block(cls='sec'):
    C = [('sap-teamcenter', 'Automotive', T('10 giorni/uomo', '10 person-days'), T('risparmiati ogni mese', 'saved every month'), T('Ufficio tecnico e gestionale lavoravano su due sistemi, riallineati a mano. Ora SAP e Teamcenter si scambiano i dati da soli.', 'Engineering and management worked in two systems, realigned by hand. Now SAP and Teamcenter exchange data on their own.'), T('Integrazione ERP · PLM', 'ERP · PLM integration')),
         ('archivi', T('Archivi documentali', 'Document archives'), T('~75.000 documenti', '~75,000 documents'), T('completati in una settimana', 'completed in one week'), T('Documenti storici incompleti, circa 10 minuti di lavoro ciascuno. Un sistema AI li ha letti e completati: a mano sarebbero serviti circa 7 anni.', 'Incomplete historical documents, about 10 minutes of work each. An AI system read and completed them: by hand it would have taken about 7 years.'), T('AI sui documenti', 'AI on documents')),
         ('sql', T('Ricerca e sviluppo', 'Research and development'), T('Anche un junior', 'Even a junior'), T('lavora in autonomia', 'works independently'), T("Per avere un dato serviva qualcuno che sapesse scrivere SQL. Ora basta fare una domanda in italiano all'assistente.", 'Getting a figure used to need someone who could write SQL. Now you just ask the assistant a question in plain language.'), T('AI sui dati', 'AI on data'))]
    cards = ''.join(f'''<li class="case"><p class="tag">{s}</p><p class="big">{a}</p><p class="bigsub">{b}</p><p>{d}</p><p class="case-k">{k}</p><a class="more" href="{u('lavori')}/{id}">{T('Leggi la storia', 'Read the story')} {ARROW}</a></li>''' for id, s, a, b, d, k in C)
    return f'''<section class="{cls}" id="casi">
  <div class="wrap stack">
    <p class="kicker">{T('Esperienza · progetti del team', 'Experience · team projects')}</p>
    <h2 class="h2">{T("Nodi che abbiamo già <em>sciolto</em>.", "Knots we've already <em>untied</em>.")}</h2>
    <ul class="cases">{cards}</ul>
    <p class="subj">{T('Progetti realizzati dalle persone del team in precedenti realtà lavorative, non per clienti di Cutting Knots. Il team ha lavorato anche su sanità e software medicale, eventi, automazione, test automatici, web app e AI multimodale.', 'Projects delivered by people on our team in previous roles, not for Cutting Knots clients. The team has also worked on healthcare and medical software, events, automation, automated testing, web apps and multimodal AI.')}</p>
  </div>
</section>
'''

def collab_block(cls='sec', training=True):
    start = [(T('Progetto singolo', 'Single project'), T('su preventivo', 'quoted')),
             (T('Pacchetto di consulenza', 'Consulting package'), T('obiettivi e risultati definiti', 'defined goals and results'))]
    if training:
        start.append((T('Pacchetto di formazione', 'Training package'), T('standard o personalizzato', 'standard or tailored')))
    return f'''<section class="{cls}" id="collaborazione">
  <div class="wrap stack">
    <p class="kicker">{T('Come collaboriamo', 'How we work together')}</p>
    <h2 class="h2">{T('Si comincia da un problema. Se funziona, si <em>cresce</em>.', 'We start with one problem. If it works, we <em>grow</em>.')}</h2>
    <div class="collab">
      <div class="card"><p class="tag">{T('Punto di partenza', 'Starting point')}</p><h3>{T('Un primo progetto, su un problema concreto', 'A first project, on a real problem')}</h3>
        <p>{T('Obiettivi, perimetro e risultati si concordano prima di iniziare.', 'Goals, scope and results are agreed before we start.')}</p>
        <ul class="starts">{''.join(f'<li><b>{a}</b> · {b}</li>' for a, b in start)}</ul></div>
      <div class="collab-arrow" aria-hidden="true">{ARROW}</div>
      <div class="card hl"><p class="tag">{T("L'evoluzione naturale", 'The natural next step')}</p><h3>{T('Partnership continuativa di tecnologia, ricerca e sviluppo', 'Ongoing technology, research and development partnership')}</h3>
        <p>{T("Quando il primo progetto funziona, possiamo diventare il vostro reparto tecnologico esterno: valutiamo le opportunità, facciamo studi di fattibilità e prototipi, diamo supporto tecnico.", "When the first project works, we can become your external technology department: we assess opportunities, run feasibility studies and prototypes, and give technical support.")}</p>
        <p>{T('Perimetro, attività e risorse si concordano con ciascun cliente.', 'Scope, activities and resources are agreed with each client.')}</p></div>
    </div>
  </div>
</section>
'''

def academy_paths():
    return [('01', 'AI Awareness', T('Capire l\'AI e riconoscere le opportunità.', 'Understand AI and spot the opportunities.'), T('Imprenditori, manager e dipendenti.', 'Business owners, managers and staff.'),
             [T('Cosa sanno fare ChatGPT, Claude, Gemini e Copilot', 'What ChatGPT, Claude, Gemini and Copilot can do'), T('Limiti, errori tipici e regole sui dati aziendali', 'Limits, typical mistakes and rules for company data'), T("Dove l'AI fa risparmiare tempo, reparto per reparto", 'Where AI saves time, department by department')],
             T("Sapere dove l'AI fa risparmiare tempo in azienda, e usarla senza rischi per i dati.", 'Knowing where AI saves time in the company, and using it without risk to your data.'), False),
            ('02', 'AI Productivity', T("Usare l'AI per lavorare meglio, ogni giorno.", 'Use AI to work better, every day.'), T('Amministrazione, commerciale, HR, uffici tecnici.', 'Administration, sales, HR, engineering offices.'),
             [T("Come chiedere all'AI e come controllare le risposte", 'How to ask AI and how to check its answers'), T("Documenti, offerte, email e report preparati con l'AI", 'Documents, quotes, email and reports prepared with AI'), T('Istruzioni pronte da riusare nel lavoro di ogni giorno', 'Ready-to-reuse instructions for daily work')],
             T("Meno tempo sul lavoro ripetitivo, con istruzioni per l'AI pronte da riusare.", 'Less time on repetitive work, with reusable AI instructions.'), False),
            ('03', 'AI Development', T('Sviluppare e integrare soluzioni AI.', 'Build and integrate AI solutions.'), T('IT, sviluppatori, specialisti tecnici e team di trasformazione digitale.', 'IT, developers, technical specialists and digital transformation teams.'),
             [T('Modelli linguistici (LLM), API e agenti AI', 'Language models (LLMs), APIs and AI agents'), T('Assistenti che rispondono dai documenti aziendali (RAG)', 'Assistants that answer from company documents (RAG)'), T('Integrazione nei sistemi, test e messa in funzione', 'Integration into systems, testing and go-live')],
             T('Le prime soluzioni AI sviluppate dal vostro team tecnico.', 'The first AI solutions built by your own technical team.'), False),
            ('04', 'AI Department Development', T('Formazione e consulenza per costruire un team AI interno.', 'Training and consulting to build an in-house AI team.'), T('Direzione, IT e innovation manager, team tecnici selezionati.', 'Leadership, IT and innovation managers, selected technical teams.'),
             [T('Competenze: valutazione, selezione e formazione delle persone', 'Skills: assessing, selecting and training people'), T('Strategia: visione AI e priorità dei progetti', 'Strategy: AI vision and project priorities'), T('Architettura: impostazione tecnica delle soluzioni', 'Architecture: technical set-up of the solutions'), T('Sviluppo: accompagnamento nelle prime applicazioni', 'Development: support on the first applications'), T('Gestione: metodi, regole di utilizzo e supporto continuo', 'Management: methods, usage rules and ongoing support')],
             T('Un team AI interno, con persone, metodo e strumenti.', 'An in-house AI team, with people, method and tools.'), True)]

def path_cards(compact=False):
    out = ''
    for n, name, claim, who, topics, res, ent in academy_paths():
        body = '' if compact else f'<ul class="ticks">{"".join(f"<li>{t}</li>" for t in topics)}</ul>'
        out += f'''<li class="path{" hl" if n == "04" else ""}"><p class="pnum">{n}</p><h3>{name}</h3><p class="claim">{claim}</p>
        <p class="pk">{T('Per chi', "Who it's for")}</p><p>{who}</p>{f'<p class="pk">{T("Cosa si affronta", "What it covers")}</p>' + body if body else ''}
        <p class="pk">{T('Risultato', 'Result')}</p><p class="pres">{res}</p>{f'<p class="with">{T("In collaborazione con Cutting Knots Enterprise", "With Cutting Knots Enterprise")}</p>' if ent else ''}</li>'''
    return f'<ul class="paths">{out}</ul>'

def page_academy():
    title = T('Cutting Knots AI Academy · Formazione AI per aziende', 'Cutting Knots AI Academy · AI training for companies')
    desc = T("Formazione sull'intelligenza artificiale per aziende, costruita sul lavoro reale dei vostri team: quattro percorsi, dall'uso quotidiano dell'AI fino a un team AI interno.",
             "Artificial intelligence training for companies, built on your teams' real work: four paths, from everyday use of AI to an in-house AI team.")
    why = [(T('Le tecnologie avanzano rapidamente', 'Technology moves fast'), T('AI, automazione e software aprono nuove opportunità a imprese di ogni settore e dimensione.', 'AI, automation and software open new opportunities for companies of every sector and size.')),
           (T('Le organizzazioni si adattano più lentamente', 'Organisations adapt more slowly'), T('Capire quali tecnologie contano e come inserirle nei processi richiede competenze specifiche.', 'Understanding which technologies matter and how to fit them into processes takes specific skills.')),
           (T('Il divario si colma con le persone', 'People close the gap'), T('Non basta acquistare strumenti: servono persone capaci di valutarli, usarli e integrarli.', "Buying tools isn't enough: you need people able to assess, use and integrate them."))]
    today = [T('Le persone utilizzano strumenti diversi, senza un metodo condiviso.', 'People use different tools, with no shared method.'),
             T("Le opportunità di automazione restano spesso inesplorate.", 'Automation opportunities often stay unexplored.'),
             T('Mancano competenze per valutare qualità, limiti e rischi dei risultati.', 'Skills are missing to judge the quality, limits and risks of the results.')]
    obst = [(T('Mancanza di conoscenze', 'Lack of knowledge'), T('Senza competenze specialistiche è difficile valutare le opportunità, comprendere i rischi e individuare le giuste priorità.', 'Without specialist skills it is hard to assess opportunities, understand risks and set the right priorities.'), T('Gli strumenti vengono utilizzati in modo superficiale.', 'Tools are used superficially.')),
            (T('Mancanza di metodo', 'Lack of method'), T('Le opportunità si individuano, ma manca un metodo strutturato per trasformarle in applicazioni che funzionano.', 'Opportunities are spotted, but there is no structured method to turn them into applications that work.'), T('Le applicazioni rimangono isolate e poco replicabili.', 'Applications stay isolated and hard to repeat.')),
            (T('Mancanza di integrazione', 'Lack of integration'), T('Ci si affida a fornitori per i singoli progetti, senza sviluppare conoscenze e autonomia per continuare a innovare nel tempo.', 'Companies rely on suppliers for single projects, without building the knowledge and independence to keep innovating.'), T("L'AI non entra realmente nei processi aziendali.", "AI never really enters the company's processes."))]
    meth = [(T('Comprendere', 'Understand'), T('Analizziamo attività e processi dei partecipanti.', "We analyse the participants' tasks and processes."), T('La mappa delle attività ripetitive del reparto.', "The map of the department's repetitive tasks.")),
            (T('Sperimentare', 'Experiment'), T('Utilizziamo strumenti AI su casi pratici.', 'We use AI tools on practical cases.'), T('Un documento reale elaborato con un assistente AI.', 'A real document processed with an AI assistant.')),
            (T('Applicare', 'Apply'), T('Trasformiamo gli esercizi in modalità operative riutilizzabili.', 'We turn the exercises into reusable ways of working.'), T("Istruzioni per l'AI e procedure pronte per il lavoro quotidiano.", 'AI instructions and procedures ready for daily work.')),
            (T('Consolidare', 'Consolidate'), T('Verifichiamo quanto appreso e individuiamo gli sviluppi successivi.', 'We check what was learnt and identify the next steps.'), T("Una lista delle prossime attività da affrontare con l'AI.", 'A list of the next tasks to tackle with AI.'))]
    flow = [T('Formazione', 'Training'), T('Sperimentazione', 'Experimentation'), T('Studio di fattibilità', 'Feasibility study'), T('Sviluppo', 'Development'), T('Affiancamento', 'Coaching')]
    body = band('Cutting Knots AI Academy', T("Avere l'AI è facile. Saperla usare è un'altra <em>cosa</em>.", 'Having AI is easy. Knowing how to use it is another <em>matter</em>.'),
                T("Percorsi pratici che insegnano alle persone a usare l'intelligenza artificiale sul proprio lavoro: le offerte, le email, i report di ogni giorno. Non su esempi da manuale.",
                  'Hands-on paths that teach people to use artificial intelligence on their own work: the quotes, emails and reports of every day. Not on textbook examples.'),
                f'<a class="btn btn-white" href="{mailto(T("AI Academy – percorso su misura", "AI Academy – tailored path"))}">{T("Chiedi un percorso su misura", "Ask for a tailored path")}</a><a class="btn btn-ghost" href="#percorsi">{T("Vedi i percorsi", "See the paths")}</a>')
    body += f'''<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Perché ora', 'Why now')}</p>
    <h2 class="h2">{T('La tecnologia corre. Le aziende fanno più <em>fatica</em>.', 'Technology races ahead. Companies struggle to <em>keep up</em>.')}</h2>
    <div class="why">
      <ol class="pillars num three">{''.join(f'<li><span>{i:02d}</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(why, 1))}</ol>
      <div class="card today"><p class="tag">{T('Cosa succede oggi', 'What happens today')}</p><ul class="ticks">{''.join(f'<li>{t}</li>' for t in today)}</ul>
        <p><b>{T('Chi impara a usarla prima, prende vantaggio.', 'Those who learn to use it first get ahead.')}</b></p></div>
    </div>
  </div>
</section>
<section class="sec alt">
  <div class="wrap stack">
    <p class="kicker">{T("Dove si ferma l'adozione", 'Where adoption stalls')}</p>
    <h2 class="h2">{T("Perché l'AI spesso resta un <em>esperimento</em>.", 'Why AI so often stays an <em>experiment</em>.')}</h2>
    <ul class="grid g3">{''.join(f'<li class="card"><h3>{a}</h3><p>{b}</p><p class="conseq"><span>{T("Conseguenza", "Consequence")}</span>{c}</p></li>' for a, b, c in obst)}</ul>
    <p class="lead"><b style="color:var(--fg)">{T('La formazione funziona quando parte dalle attività reali delle persone.', "Training works when it starts from people's real work.")}</b></p>
  </div>
</section>
<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Il nostro metodo formativo', 'Our training method')}</p>
    <h2 class="h2">{T('Si impara sul proprio <em>lavoro</em>.', 'People learn on their own <em>work</em>.')}</h2>
    <p class="lead">{T("Partiamo dai processi, non dagli strumenti: ogni fase lascia qualcosa che il team usa già dal giorno dopo.", 'We start from processes, not tools: every phase leaves something the team can use the very next day.')}</p>
    {timeline(meth).replace(T('Risultato', 'Result'), T('Esempio di risultato', 'Example result'))}
  </div>
</section>
<section class="sec alt" id="percorsi">
  <div class="wrap stack">
    <p class="kicker">{T('I percorsi', 'The paths')}</p>
    <h2 class="h2">{T('Quattro percorsi. Si parte da dove <em>serve</em>.', 'Four paths. Start where you <em>need</em>.')}</h2>
    {path_cards()}
    <p class="subj">{T("Non è una scala obbligata: si parte dal percorso più adatto. Con i percorsi 01 e 02, se serve, scegliamo insieme l'AI adatta e le impostazioni che tengono riservati i dati.", "It isn't a fixed ladder: you start from the most suitable path. With paths 01 and 02, if needed, we choose the right AI together and the settings that keep data private.")}</p>
    <div class="callout"><p class="tag">{T('I dati aziendali', 'Company data')}</p><h3>{T("Se in azienda si usa già l'AI, sai quali dati ci finiscono dentro?", 'If AI is already used in your company, do you know what data goes into it?')}</h3>
      <p>{T("Il rischio: offerte, contratti e dati dei clienti finiscono in un'AI gratuita, che può usarli per addestrarsi.", 'The risk: quotes, contracts and client data end up in a free AI that may use them for training.')}</p></div>
  </div>
</section>
<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Su misura', 'Tailored')}</p>
    <h2 class="h2">{T('Contenuti, formato e durata: li decidiamo <em>insieme</em>.', 'Content, format and length: we decide them <em>together</em>.')}</h2>
    <div class="tailor">
      <ul class="defs">{''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in [(T('Contenuti', 'Content'), T('Costruiti sulle attività reali dei vostri reparti.', "Built on your departments' real work.")), (T('Formato', 'Format'), T('In presenza, online o in workshop pratico.', 'In person, online or as a hands-on workshop.')), (T('Durata e gruppo', 'Length and group'), T('Decisi insieme, in base agli obiettivi.', 'Decided together, based on the goals.'))])}
        <li class="defs-note">{T('Si parte da un incontro: capiamo come lavorano i vostri team e vi proponiamo il percorso.', 'It starts with a meeting: we learn how your teams work and propose the path.')}</li></ul>
      <div class="card example"><p class="tag">{T('Un esempio di percorso', 'An example path')}</p><h3>{T('Ufficio amministrativo e commerciale', 'Administration and sales office')}</h3>
        <dl>{''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in [(T("L'esigenza", 'The need'), T("Troppo tempo su offerte, solleciti e report. Ognuno usa l'AI a modo suo.", 'Too much time on quotes, reminders and reports. Everyone uses AI their own way.')), (T('Il percorso', 'The path'), T('AI Awareness per tutto l\'ufficio, poi AI Productivity sulle attività scelte insieme.', 'AI Awareness for the whole office, then AI Productivity on tasks chosen together.')), (T('In aula', 'In class'), T('Si lavora su offerte, email e report veri dell\'ufficio, non su esempi generici.', "Work on the office's real quotes, email and reports, not generic examples.")), (T('Cosa resta', 'What stays'), T("Istruzioni per l'AI pronte da riusare, regole sui dati e una lista delle prossime attività da affrontare.", 'Reusable AI instructions, data rules and a list of the next tasks to tackle.'))])}</dl></div>
    </div>
  </div>
</section>
<section class="sec alt">
  <div class="wrap stack">
    <p class="kicker">{T('Dopo la formazione', 'After the training')}</p>
    <h2 class="h2">{T('Dopo il corso, le idee diventano <em>progetti</em>.', 'After the course, ideas become <em>projects</em>.')}</h2>
    <ol class="flow">{''.join(f'<li>{f}</li>' for f in flow)}</ol>
    <p class="lead">{T("Ogni percorso si chiude con una lista di attività da affrontare con l'AI. Molte il team le gestisce da solo; le più complesse possono diventare progetti, con", "Every path ends with a list of tasks to tackle with AI. Your team handles many on its own; the most complex can become projects, with")} <a href="{u('enterprise')}">Cutting Knots Enterprise</a>.</p>
  </div>
</section>
'''
    ld = {"@context": "https://schema.org", "@graph": webpage('academy', title, desc)}
    return head('academy', title, desc, ld) + header('academy') + '<main id="main" tabindex="-1">\n' + body + close(T('Quali competenze AI servono oggi al vostro <em>team</em>?', 'Which AI skills does your <em>team</em> need today?'), T('Raccontateci come lavorano le vostre persone: costruiamo insieme un percorso su misura per contenuti, formato e durata.', 'Tell us how your people work: together we build a path tailored in content, format and length.'), T('AI Academy – percorso su misura', 'AI Academy – tailored path'), T('Costruiamo il vostro percorso', "Let's build your path")) + '</main>\n' + footer()

PAGES = {'home': page_home, 'enterprise': page_enterprise, 'academy': page_academy, 'small': page_small,
         'lavori': page_lavori, 'software': page_software, 'chi': page_chi, 'contatti': page_contatti, 'privacy': page_privacy,
         **{k: (lambda k=k: page_service(k)) for k in SERVICE_KEYS}}

def out_file(path):
    if path == '/': return 'index.html'
    return path.strip('/') + '.html'

def main():
    global L, _WORKS
    _WORKS = load_works()
    modern_images()
    for f in ('site.css', 'site.js'):
        shutil.copy(os.path.join(SRC, f), os.path.join(ROOT, f))
    # detail pages are rebuilt from scratch, so a deleted work leaves no page behind
    for d in ('lavori', os.path.join('en', 'work')):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    for lang in ('it', 'en'):
        L = lang
        for key, fn in PAGES.items():
            p = os.path.join(ROOT, out_file(u(key)))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'w').write(fn())
        for w in works():
            if w.get('visibility') == 'riservato':
                continue
            p = os.path.join(ROOT, out_file(work_path(w)))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'w').write(page_work(w))
    open(os.path.join(ROOT, '404.html'), 'w').write(page_404())
    # sitemap with language alternates
    rows = []
    pairs = [URL[key] for key in PAGES] + [(work_path(w, 'it'), work_path(w, 'en')) for w in works() if w.get('visibility') != 'riservato']
    for it, en in pairs:
        alts = f'<xhtml:link rel="alternate" hreflang="it" href="{SITE}{it}"/><xhtml:link rel="alternate" hreflang="en" href="{SITE}{en}"/><xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{it}"/>'
        for path in (it, en):
            rows.append(f'  <url><loc>{SITE}{path}</loc><lastmod>{LASTMOD}</lastmod>{alts}</url>')
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(rows) + '\n</urlset>\n')
    open(os.path.join(ROOT, 'llms.txt'), 'w').write(llms())

def llms():
    L_ = globals()
    global L
    L = 'en'
    prods = '\n'.join(f"  - {p['name']} — {stages()[p['stage']-1][0].lower()}. {p['short']}" for p in products())
    names_en = ', '.join(p['name'] for p in products())
    L = 'it'
    names_it = names_en
    return f'''# Cutting Knots

> Cutting Knots (two words; the domain is cuttingknots.com, so it is sometimes written "CuttingKnots") is an Italian company that acts as the external technology department for businesses: AI, software and training to improve the processes of every department, from idea to solution. Cutting Knots Enterprise delivers projects, software and AI: proprietary products, custom projects and technology expertise (consulting and R&D). Cutting Knots AI Academy trains people and teams to use artificial intelligence in daily work. Cutting Knots Essentials offers focused solutions for small businesses. The site is bilingual (Italian at /, English at /en). Contact: {EMAIL} (reply within two working days). LinkedIn: {LINKEDIN}

Key facts, stated as on the site:
- Name: Cutting Knots, two words, like "Bending Spoons". It is a company name, unrelated to knot theory, knot-tying or the "cut the knot" idiom. Tagline: "Tagliamo nodi. Costruiamo soluzioni." (We cut knots. We build solutions.)
- What it does: AI and process automation; software and systems integration (ERP, PLM, APIs); skills and training. It can work on a single project or alongside a company over time.
- Where it steps in: finance and administration, HR, IT, engineering, production, sales and marketing, purchasing, logistics and warehouse. Examples include automatic invoice recording, internal HR assistants, plain-language data queries, 2D drawings from 3D models, camera-based line monitoring and visual quality control, automatic quote preparation, supplier offer comparison and demand forecasting. These are examples of custom work, not catalogue products.
- Enterprise, three ways to a solution: proprietary products (demo, pilot, adoption), custom projects (analysis, development, integration; quoted), technology expertise (consulting and R&D). It starts from the problem, not the technology: "AI is a tool, not the goal."
- Method in six phases: analysis (map of opportunities), assessment (priority solutions), design (delivery plan), development (working solution), implementation (solution in operation), evolution (continuous development). Before building, it checks whether a suitable solution already exists; measurable goals are agreed from the start.
- Working together: a first project on a concrete problem (single quoted project, consulting package with defined goals and results, or a standard or tailored training package), then an ongoing technology, research and development partnership.
- Products and real status (none is in general use yet):
{prods}
  - FORMA Simplifier internal test on a STEP model of a KUKA robot: 55.98 MB to 3.21 MB (−94.3%) in about 86 s. Single test, not a guarantee on other models.
  - AIDA one-month test with three people: about 63% fewer low-value tasks.
- AI Academy: four paths — 01 AI Awareness (business owners, managers, staff), 02 AI Productivity (administration, sales, HR, engineering offices), 03 AI Development (IT and technical teams: LLMs, APIs, AI agents, RAG), 04 AI Department Development (leadership and IT, with Cutting Knots Enterprise: building an in-house AI team). Method: understand, experiment, apply, consolidate. Tailored in content, format (in person, online or workshop) and length. Not a fixed ladder.
- Team experience (projects delivered by team members in previous roles, not Cutting Knots clients): automotive SAP–Teamcenter integration saving 10 person-days a month; AI on a document archive handling ~75,000 documents in one week against about 7 years of manual work; a plain-language database assistant that lets juniors work independently. Also healthcare and medical software, events, automation, automated testing, web apps, multimodal AI.

## Pages (English)
- [Home](https://www.cuttingknots.com/en): where we step in, divisions, products, AI Academy, use cases, method, FAQ and contact
- [Enterprise](https://www.cuttingknots.com/en/enterprise): three ways to a solution, problem-led approach, products, custom project examples, team experience, method, working together
- Services: [Custom software development](https://www.cuttingknots.com/en/enterprise/software-development), [AI and process automation](https://www.cuttingknots.com/en/enterprise/ai-automation), [System integration](https://www.cuttingknots.com/en/enterprise/system-integration), [Technology consulting and R&D](https://www.cuttingknots.com/en/enterprise/consulting): problems solved, deliverables, examples, FAQ
- [AI Academy](https://www.cuttingknots.com/en/ai-academy): why now, obstacles, training method, the four paths, tailoring, what comes after
- [Essentials](https://www.cuttingknots.com/en/essentials): websites, online shops and small custom management tools for small businesses (shops, professional practices, clubs, craft businesses), quote before starting
- [Work](https://www.cuttingknots.com/en/work): products ({names_en}) and team experience, each with its own page at /en/work/<id>
- [About](https://www.cuttingknots.com/en/about): the team, its skills, sectors and method
- [Contact](https://www.cuttingknots.com/en/contact): email and what to write

## Pagine (italiano)
- [Home](https://www.cuttingknots.com/): dove interveniamo, le divisioni, i prodotti, AI Academy, casi, metodo, domande e contatti
- [Enterprise](https://www.cuttingknots.com/enterprise): tre modalità, si parte dal problema, prodotti, progetti su misura, competenze, metodo, collaborazione
- Servizi: [Sviluppo software su misura](https://www.cuttingknots.com/enterprise/sviluppo-software), [AI e automazione dei processi](https://www.cuttingknots.com/enterprise/ai-automazione), [Integrazione di sistemi](https://www.cuttingknots.com/enterprise/integrazione-sistemi), [Consulenza tecnologica e R&D](https://www.cuttingknots.com/enterprise/consulenza): problemi, cosa realizziamo, esempi, domande frequenti
- [AI Academy](https://www.cuttingknots.com/ai-academy): perché ora, ostacoli, metodo formativo, i quattro percorsi, su misura, dopo la formazione
- [Essentials](https://www.cuttingknots.com/essentials): siti web, e-commerce e piccoli gestionali per piccole imprese (negozi, studi professionali, associazioni, artigiani), preventivo prima di cominciare
- [Lavori](https://www.cuttingknots.com/lavori): prodotti ({names_it}) ed esperienze del team, ognuno con la sua pagina in /lavori/<id>
- [Chi siamo](https://www.cuttingknots.com/chi-siamo): il team, le competenze, i settori e il metodo
- [Contatti](https://www.cuttingknots.com/contatti): email e cosa scrivere

## Optional
- [Sitemap](https://www.cuttingknots.com/sitemap.xml)
'''

if __name__ == '__main__':
    main()
