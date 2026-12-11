#!/usr/bin/env python3
"""Cutting Knots site generator.

Run from the repository root:  python3 src/build.py
Writes every page (Italian and English) into the repository root, plus
site.css / site.js (copied with a content hash), sitemap.xml and llms.txt.
The village pages (villaggio.html, village.html), game.css and ck.js are not touched.
"""
import hashlib, html, json, os, shutil
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src')
SITE = 'https://www.cuttingknots.com'
EMAIL = 'info@cuttingknots.com'
LINKEDIN = 'https://www.linkedin.com/company/cutting-knots'
LASTMOD = '2026-12-11'
KN = json.load(open(os.path.join(SRC, 'knot.json')))
LOGO = open(os.path.join(SRC, 'logo.svg')).read()

# page key -> (Italian path, English path)
URL = {
    'home': ('/', '/en'),
    'enterprise': ('/enterprise', '/en/enterprise'),
    'academy': ('/ai-academy', '/en/ai-academy'),
    'small': ('/essentials', '/en/essentials'),
    'prodotti': ('/prodotti', '/products'),
    'esperienze': ('/esperienze', '/experience'),
    'chi': ('/chi-siamo', '/about'),
    'contatti': ('/contatti', '/contact'),
    'villaggio': ('/villaggio', '/village'),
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

# ------------------------------------------------------------------ shared data
def products():
    return [
        dict(id='vigil', name='VIGIL', stage=2,
             cat=T('Produzione e operations · computer vision industriale', 'Production and operations · industrial computer vision'),
             short=T('Analizza in diretta le telecamere di linea: cicli, fermate e OEE.', 'Analyses line cameras live: cycles, stops and OEE.'),
             img='/img/vigil-dashboard.jpg', w=1200, h=713,
             alt=T('Interfaccia di VIGIL con la vista live della linea', 'VIGIL interface with the live line view'),
             cap=T('Interfaccia dimostrativa, dati simulati', 'Demo interface, simulated data'),
             who=T('Responsabili di produzione e operations che vogliono misurare cicli, fermate e OEE di linee e macchine.',
                   'Production and operations managers who want to measure cycles, stops and OEE on lines and machines.'),
             problem=T('Produzione difficile da misurare in tempo reale.', 'Production that is hard to measure in real time.'),
             today=T('Le telecamere di linea riconoscono scatole, scarti, splitter e pusher e il flusso di prodotti al minuto. Gli algoritmi di computer vision ne ricavano cicli, fermate e OEE, consultabili dagli operatori. La versione attuale usa dati simulati.',
                     'Line cameras recognise boxes, rejects, splitters and pushers and the product flow per minute. Computer vision algorithms turn this into cycles, stops and OEE that operators can consult. The current version uses simulated data.'),
             next=T('Validazione su linee reali.', 'Validation on real lines.'),
             can=T("Chiederci una dimostrazione dell'interfaccia, con dati simulati, o informazioni sulla validazione sul campo.",
                   'Ask us for a demo of the interface, with simulated data, or for information on field validation.'),
             cta=T('Chiedi una dimostrazione', 'Ask for a demo'), subj=T('VIGIL – richiesta dimostrazione', 'VIGIL – demo request'),
             flow=[(T('Input', 'Input'), T('Immagini e video acquisiti dalle telecamere.', 'Images and video from the cameras.')),
                   (T('Analisi', 'Analysis'), T('Algoritmi di computer vision identificano gli eventi di interesse.', 'Computer vision algorithms identify the events that matter.')),
                   (T('Output', 'Output'), T('Cicli, fermate e OEE consultabili dagli operatori.', 'Cycles, stops and OEE operators can consult.'))],
             img2='/img/vigil-detection.jpg', w2=1000, h2=750, cap2=T('Evento rilevato: oggetti riconosciuti in linea', 'Detected event: objects recognised on the line')),
        dict(id='forma', name='FORMA Simplifier', logo='/img/forma-simplifier-negativo.svg', stage=3,
             cat=T('Ufficio tecnico · semplificazione di modelli 3D', 'Engineering · 3D model simplification'),
             former=T('Prima si chiamava 3D STEP Simplifier.', 'Formerly 3D STEP Simplifier.'),
             short=T('Alleggerisce i modelli 3D STEP mantenendo forma e dimensioni.', 'Makes 3D STEP models lighter while keeping shape and dimensions.'),
             img='/img/step-simplified.jpg', w=600, h=570, contain=True,
             alt=T('Modello 3D di un robot KUKA semplificato', 'Simplified 3D model of a KUKA robot'),
             cap=T('Prova interna su un robot KUKA: da 55,98 a 3,21 MB', 'Internal test on a KUKA robot: 55.98 to 3.21 MB'),
             who=T('Uffici tecnici e commerciali che gestiscono librerie di modelli 3D, layout di offerta e scambio di file con clienti e fornitori.',
                   'Engineering and sales teams that manage 3D model libraries, quotation layouts and file exchange with clients and suppliers.'),
             problem=T('I file CAD 3D grandi e complessi sono difficili da gestire, condividere e riutilizzare.', 'Large, complex 3D CAD files are hard to manage, share and reuse.'),
             today=T('Semplifica la geometria e produce modelli più leggeri, preservando forma, struttura e dimensioni complessive. Il file semplificato mantiene la suddivisione in parti e sottoparti e resta modificabile nei principali ambienti CAD.',
                     'It simplifies the geometry and produces lighter models, preserving overall shape, structure and dimensions. The simplified file keeps its parts and sub-parts and stays editable in the main CAD environments.'),
             next=T('Concludere la fase pilota prima del rilascio.', 'Complete the pilot before release.'),
             can=T('Raccontarci su quali modelli lavorate (dimensioni tipiche, uso): valutiamo insieme se il vostro caso si presta a una prova.',
                   "Tell us which models you work with (typical size, use): we'll assess together whether your case suits a trial."),
             cta=T('Chiedi informazioni', 'Ask for information'), subj=T('FORMA Simplifier – richiesta informazioni', 'FORMA Simplifier – information request'),
             metrics=[(T('−94,3%', '−94.3%'), T('dimensione del file', 'file size')), ('~86 s', T('tempo di elaborazione', 'processing time'))],
             mnote=T('Prova interna su un singolo modello STEP di un robot KUKA: non è una garanzia di prestazione su altri modelli.',
                     'Internal test on a single STEP model of a KUKA robot: not a performance guarantee for other models.')),
        dict(id='aida', name='AIDA', stage=1,
             cat=T('Produttività · assistente personale intelligente', 'Productivity · intelligent personal assistant'),
             short=T("Trasforma email, appunti e impegni in un'agenda della giornata.", 'Turns email, notes and appointments into a plan for the day.'),
             img='/img/aida-calendar.jpg', w=1200, h=596,
             alt=T('Calendario settimanale organizzato da AIDA', 'Weekly calendar organised by AIDA'),
             cap=T('Versione in sviluppo', 'Version in development'),
             who=T('Chi deve tenere insieme email, appunti, attività e scadenze, da solo o in un piccolo team.',
                   'People who have to keep email, notes, tasks and deadlines together, alone or in a small team.'),
             problem=T('Email, appunti, attività e scadenze sparsi tra strumenti diversi: organizzare la giornata diventa un lavoro a sé.',
                       'Email, notes, tasks and deadlines spread across different tools: organising the day becomes a job in itself.'),
             today=T('Un assistente che trasforma email e appunti in attività e appuntamenti e organizza la giornata in una vista unica. Oggi organizza le attività, pianifica la giornata, controlla le scadenze, prepara i report e lavora con Outlook e Gmail.',
                     'An assistant that turns email and notes into tasks and appointments and organises the day in a single view. Today it organises tasks, plans the day, tracks deadlines, prepares reports and works with Outlook and Gmail.'),
             next=T('Proseguire lo sviluppo partendo dai risultati del primo test.', 'Continue development from the results of the first test.'),
             can=T('Scriverci se ti interessa: ti diciamo come procede lo sviluppo.', "Write to us if you're interested: we'll tell you how development is going."),
             cta=T('Chiedi informazioni', 'Ask for information'), subj=T('AIDA – richiesta informazioni', 'AIDA – information request'),
             metrics=[('~63%', T('attività a basso valore aggiunto in meno', 'fewer low-value tasks'))],
             mnote=T('Test di un mese con tre persone: migliore gestione delle attività giornaliere e condivisione delle informazioni, KPI calcolati sulle attività svolte nei progetti.',
                     'One-month test with three people: better handling of daily tasks and information sharing, KPIs calculated on the tasks done in projects.')),
        dict(id='orion', name='ORION', stage=1,
             cat=T('Commercial intelligence · relazioni professionali', 'Commercial intelligence · professional relationships'),
             short=T("Organizza contatti e relazioni professionali e ne segue l'evoluzione.", 'Organises contacts and professional relationships and follows how they evolve.'),
             art=True, alt=T('Schema di ORION: persone, aziende e progetti collegati', 'ORION diagram: people, companies and projects connected'),
             cap=T('In sviluppo', 'In development'),
             who=T('Professionisti che vogliono tenere traccia della posizione lavorativa dei propri clienti e dei progetti svolti con loro.',
                   "Professionals who want to keep track of their clients' roles and of the projects done with them."),
             problem=T('Un CRM registra contatti e trattative come schede statiche: se un contatto cambia ruolo o azienda, la relazione si perde.',
                       'A CRM stores contacts and deals as static records: when a contact changes role or company, the relationship is lost.'),
             today=T("Una piattaforma per organizzare aziende, contatti e relazioni professionali, seguirne l'evoluzione nel tempo e far emergere possibili opportunità. Mette al centro le persone e la loro storia professionale: ruoli, aziende, progetti svolti insieme.",
                     'A platform to organise companies, contacts and professional relationships, follow how they evolve and bring opportunities to light. It puts people and their professional history at the centre: roles, companies, projects done together.'),
             next=T('Proseguire lo sviluppo.', 'Continue development.'),
             can=T('Scriverci se ti interessa: ti diciamo come procede lo sviluppo.', "Write to us if you're interested: we'll tell you how development is going."),
             cta=T('Chiedi informazioni', 'Ask for information'), subj=T('ORION – richiesta informazioni', 'ORION – information request')),
    ]

def stages():
    return [(T('In sviluppo', 'In development'), T('Lo stiamo costruendo: non si può ancora provare.', "We are building it: it can't be tried yet.")),
            (T('Prototipo', 'Prototype'), T('Esiste una versione dimostrativa; la prova in un contesto reale è ancora da fare.', 'A demo version exists; trying it in a real setting is still to come.')),
            (T('Pilota', 'Pilot'), T('Lo stiamo provando su casi reali, prima del rilascio.', 'We are trying it on real cases, before release.')),
            (T('In uso', 'In use'), T('Disponibile e in uso.', 'Available and in use.'))]

def experiences():
    X = lambda id, sector, title, ctx, prob, did, res, note=None, tech=None: dict(id=id, sector=sector, title=title, ctx=ctx, prob=prob, did=did, res=res, note=note, tech=tech)
    return [
        X('sap-teamcenter', 'Automotive', T('Far dialogare SAP e Teamcenter', 'Making SAP and Teamcenter talk'),
          T("In un'azienda automotive, ufficio tecnico e gestionale lavoravano su due sistemi separati: Teamcenter per i progetti, SAP per la gestione.", 'In an automotive company, engineering and management worked on two separate systems: Teamcenter for projects, SAP for management.'),
          T('Dati di ingegneria e gestionali su sistemi separati, da allineare a mano.', 'Engineering and management data on separate systems, aligned by hand.'),
          T("Un'applicazione che collega i due sistemi e automatizza lo scambio di dati.", 'An application that connects the two systems and automates the data exchange.'),
          T('10 giorni/uomo al mese risparmiati nella gestione dei test e dei componenti per lo sviluppo dei veicoli.', '10 person-days a month saved in managing tests and components for vehicle development.'),
          tech=T('Integrazione ERP (SAP) e PLM (Teamcenter).', 'ERP (SAP) and PLM (Teamcenter) integration.')),
        X('archivi', T('Archivi documentali', 'Document archives'), T("Completare un archivio storico con l'AI", 'Completing a historical archive with AI'),
          T('Documenti storici scansionati, con informazioni incomplete da completare con dati presi dal web.', 'Scanned historical documents with incomplete information, to be completed with data from the web.'),
          T('Completarli a mano richiedeva in media 10 minuti a documento.', 'Completing them by hand took 10 minutes per document on average.'),
          T('Un sistema AI che legge i documenti scansionati, trova sul web quelli corrispondenti e ne recupera i dati.', 'An AI system that reads the scanned documents, finds the matching ones on the web and retrieves their data.'),
          T('~75.000 documenti gestiti e analizzati in una settimana, contro circa 7 anni di lavoro manuale di una persona.', '~75,000 documents handled and analysed in one week, against about 7 years of manual work for one person.'),
          tech=T('OCR, agenti AI, ricerca web e acquisizione dei metadati.', 'OCR, AI agents, web search and metadata acquisition.')),
        X('sql', T('Ricerca e sviluppo', 'Research and development'), T('Domande al database in linguaggio comune', 'Asking a database in plain language'),
          T('Un gruppo di ricerca e sviluppo che lavora ogni giorno su un database.', 'A research and development group working on a database every day.'),
          T('Per avere un dato dal database serviva un tecnico esperto, capace di scrivere codice SQL.', 'Getting a figure out of the database needed an expert able to write SQL.'),
          T('Un assistente AI che riceve una domanda in linguaggio comune, interroga il database e dà una risposta chiara.', 'An AI assistant that takes a question in plain language, queries the database and gives a clear answer.'),
          T('Prima serviva un senior: ora anche un junior lavora in autonomia, con risposte molto più rapide.', 'It used to need a senior: now a junior works independently too, with much faster answers.'),
          T("Per confronto: i migliori sistemi AI raggiungono l'83–91% di risposte corrette nei test pubblici BIRD e Spider.", 'For comparison: the best AI systems reach 83–91% correct answers in the public BIRD and Spider benchmarks.'),
          tech=T('LLM, SQL e database.', 'LLMs, SQL and databases.')),
        X('omniqual', T('Sanità · software medicale', 'Healthcare · medical software'), T("OmniQual Engine: l'IA che scrive i test", 'OmniQual Engine: the AI that writes tests'),
          T('Un software medicale certificato va provato simulando quello che fa un utente. Questi test venivano scritti a mano.', 'Certified medical software has to be tested by simulating what a user does. These tests were written by hand.'),
          T("Scrivere e controllare i test a mano era lento, e non c'era modo di sapere se coprivano tutti i casi.", 'Writing and checking tests by hand was slow, and there was no way to know whether they covered every case.'),
          T("Un'applicazione che legge il codice e un test di esempio, capisce come è fatto e ne scrive di nuovi da sola.", 'An application that reads the code and a sample test, understands how it works and writes new ones on its own.'),
          T('Test generati in automatico, bug individuati, controllo dei casi mancanti e proposte di nuovi test.', 'Tests generated automatically, bugs found, missing cases checked and new tests proposed.')),
        X('cronofest', T('Eventi', 'Events'), T("CronoFest: un'app per organizzare un evento", 'CronoFest: an app to run an event'),
          T('Un evento con molte aree e ruoli diversi: amministratori, organizzatori, responsabili di area e persone che devono solo consultare.', 'An event with many areas and roles: administrators, organisers, area leads and people who only need to look things up.'),
          T('Programma, attività e materiali erano sparsi tra le aree, e ognuno doveva poter modificare solo la propria parte.', 'Schedule, activities and materials were scattered across areas, and everyone had to edit only their own part.'),
          T("Un'app con il programma di ogni area, un assistente vocale per aggiungere attività parlando e la gestione del magazzino.", "An app with each area's schedule, a voice assistant to add activities by speaking, and inventory management."),
          T("Un'unica dashboard: ognuno vede quello che gli serve e modifica solo la propria area.", 'A single dashboard: everyone sees what they need and edits only their own area.')),
        X('omop', T('Sanità', 'Healthcare'), T('Dati clinici in uno standard internazionale', 'Clinical data in an international standard'),
          T('Le prestazioni di un pronto soccorso, registrate dal 2008 con codici interni, andavano convertite nello standard internazionale OMOP.', 'Emergency department records, coded internally since 2008, had to be converted to the international OMOP standard.'),
          T('Bisognava abbinare termini in italiano a oltre 2 milioni di voci dello standard.', 'Italian terms had to be matched to more than 2 million entries in the standard.'),
          T('Un gruppo di agenti IA che traduce i termini e trova la voce corrispondente nello standard.', 'A group of AI agents that translates the terms and finds the matching entry in the standard.'),
          T('Nel test del progetto la voce corretta è tra le prime 5 proposte in circa il 97% dei casi; per i software tradizionali il materiale di progetto indica il 67%.', 'In the project test the correct entry was among the top 5 suggestions in about 97% of cases; the project material gives 67% for traditional software.'),
          T('Nota sul dato: il 97% indica quante volte la voce corretta compare tra le prime 5 proposte nel test del progetto. Il materiale di progetto non descrive come è stato misurato il 67% dei software tradizionali.', "About this figure: 97% is how often the correct entry appeared among the top 5 suggestions in the project test. The project material doesn't describe how the 67% for traditional software was measured.")),
    ]

def xp_link(id):
    t = {e['id']: e['title'] for e in experiences()}[id]
    return f'<a href="{u("esperienze")}#{id}">{esc(t)}</a>'

# ------------------------------------------------------------------ layout
def head(key, title, desc, jsonld, extra=''):
    path = u(key)
    it, en = URL[key]
    css = f'/site.css?v={hsh(os.path.join(ROOT, "site.css"))}'
    data = json.dumps(jsonld, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return f'''<!doctype html>
<html lang="{L}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&family=Outfit:wght@500;600;700&display=swap">
<link rel="stylesheet" href="{css}">
<script>try{{var t=localStorage.getItem("ck-theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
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
    return [('prodotti', T('Prodotti', 'Products')), ('esperienze', T('Esperienze', 'Experience')), ('chi', T('Chi siamo', 'About'))]

def divisions():
    return [('enterprise', 'Enterprise', T('Progetti, software e AI', 'Projects, software and AI')),
            ('academy', 'AI Academy', T('Formazione AI su misura', 'Tailored AI training')),
            ('small', 'Essentials', T('Soluzioni mirate per piccole imprese', 'Focused solutions for small businesses'))]

def header(key):
    other = 'en' if L == 'it' else 'it'
    alt = u(key, other)
    cur = lambda k: ' aria-current="page"' if k == key else ''
    in_div = key in ('enterprise', 'academy', 'small')
    chev = '<svg aria-hidden="true" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>'
    panel = ''.join(f'<a href="{u(k)}"{cur(k)}><b><span>Cutting Knots</span> {n}</b><small>{d}</small></a>' for k, n, d in divisions())
    dd = (f'<div class="dd"><button class="dd-btn{" on" if in_div else ""}" type="button" aria-expanded="false" aria-controls="dd-div">{T("Divisioni", "Divisions")} {chev}</button>'
          f'<div class="dd-panel" id="dd-div" hidden>{panel}</div></div>')
    links = dd + ''.join(f'<a href="{u(k)}"{cur(k)}>{n}</a>' for k, n in nav_items())
    big = (f'<p class="sheet-k">{T("Le nostre divisioni", "Our divisions")}</p>'
           + ''.join(f'<a class="big div" href="{u(k)}"{cur(k)}>{n}<small>{d}</small></a>' for k, n, d in divisions())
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
      <p>{T('Cutting Knots: il tuo reparto tecnologico esterno. AI, software e formazione per le aziende.', 'Cutting Knots: your external technology department. AI, software and training for companies.')}</p></div>
    <div class="f-cols">
      {col('Cutting Knots', [('Enterprise', u('enterprise'), ''), ('AI Academy', u('academy'), ''), ('Essentials', u('small'), '')])}
      {col(T('Azienda', 'Company'), [(T('Prodotti', 'Products'), u('prodotti'), ''), (T('Esperienze', 'Experience'), u('esperienze'), ''), (T('Chi siamo', 'About'), u('chi'), '')])}
      {col(T('Contatti', 'Contact'), [(EMAIL, 'mailto:' + EMAIL, ''), ('LinkedIn', LINKEDIN, ' rel="noopener"'), (T('Scrivici', 'Write to us'), u('contatti'), '')])}
    </div>
    <div class="f-bottom">
      <span>© 2026 Cutting Knots</span>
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
    title = title or T('Individuiamo insieme la prossima <em>opportunità</em>.', "Let's find your next <em>opportunity</em> together.")
    text = text or T("Partiamo da una sfida reale della tua azienda: ascoltiamo le esigenze, individuiamo un'opportunità tecnologica e valutiamo insieme il primo passo. Rispondiamo entro due giorni lavorativi.",
                     "We start from a real challenge in your company: we listen to your needs, find a technology opportunity and work out the first step together. We reply within two working days.")
    subj = subj or T('Primo incontro con Cutting Knots', 'First meeting with Cutting Knots')
    cta = cta or T('Organizziamo un primo incontro', "Let's set up a first meeting")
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

def prod_cards(link_to_page=True):
    out = []
    for p in products():
        name = (f'<img src="{p["logo"]}" alt="{p["name"]}" width="142" height="24" style="height:24px;width:auto;align-self:flex-start">'
                if p.get('logo') else f'<h3>{p["name"]}</h3>')
        st = stages()[p['stage'] - 1][0]
        cls = {3: 'pilot', 2: 'proto'}.get(p['stage'], '')
        out.append(f'''<li class="prod">{prod_fig(p)}<div class="prod-b"><p class="pcat">{p['cat'].split(' · ')[0]}</p>{name}<p>{esc(p["short"])}</p><span class="st {cls}"><i></i>{T('Stato', 'Status')}: {st.lower()}</span>
          <a href="{u('prodotti')}#{p['id']}">{T('Scheda del prodotto', 'Product details')}</a></div></li>''')
    return '<ul class="prods">' + ''.join(out) + '</ul>'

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
    <h2 class="h2">{T("Dall'analisi all'evoluzione, costruito sull'<em>azienda</em>.", 'From analysis to evolution, built around <em>your company</em>.')}</h2>
    {timeline(st, 't6')}
    <h3 class="sub-k">{T('Tre principi', 'Three principles')}</h3>
    <ul class="principles">{''.join(f'<li><b>{a}</b> {b}</li>' for a, b in pr)}</ul>
  </div>
</section>
'''

def divisions_block():
    pillars = [(T('AI e automazione dei processi', 'AI and process automation'), T('Identificazione e sviluppo di applicazioni AI, automazione di attività e flussi di lavoro.', 'Identifying and building AI applications, automating tasks and workflows.')),
               (T('Software e integrazione', 'Software and integration'), T('Sviluppo di applicazioni, piattaforme e collegamenti tra sistemi aziendali.', 'Building applications, platforms and links between business systems.')),
               (T('Competenze e formazione', 'Skills and training'), T('Formazione e affiancamento per sviluppare autonomia tecnologica interna.', 'Training and coaching to build in-house technology independence.'))]
    D = [('enterprise', 'Enterprise', T('Progetti, software e AI', 'Projects, software and AI'), T('Prodotti proprietari, progetti su misura e competenze tecnologiche per le esigenze delle aziende.', 'Proprietary products, custom projects and technology expertise for company needs.')),
         ('academy', 'AI Academy', T('Formazione', 'Training'), T("Percorsi pratici per usare l'intelligenza artificiale nel lavoro quotidiano, su misura per ogni team.", 'Hands-on paths to use artificial intelligence in daily work, tailored to each team.'))]
    cards = ''.join(f'''<li class="card div{" hl" if i == 0 else ""}"><p class="tag">{t}</p><h3><span>Cutting Knots</span>{n}</h3><p>{d}</p>{more(u(k), T('Scopri', 'Explore') + ' ' + n)}</li>''' for i, (k, n, t, d) in enumerate(D))
    return f'''<section class="sec alt" id="divisioni">
  <div class="wrap stack">
    <p class="kicker">{T('Chi siamo', 'Who we are')}</p>
    <h2 class="h2">{T("Il tuo reparto tecnologico esterno. Dall'idea alla <em>soluzione</em>.", 'Your external technology department. From idea to <em>solution</em>.')}</h2>
    <ol class="pillars num">{''.join(f'<li><span>{i:02d}</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(pillars, 1))}</ol>
    <ul class="grid g2" style="margin-top:28px">{cards}</ul>
    <p class="lead">{T("Un partner che può intervenire su un singolo progetto o affiancare l'azienda nel tempo, integrandosi con le risorse e i sistemi già presenti.", 'A partner that can step in on a single project or stand beside the company over time, working with the people and systems already in place.')}</p>
  </div>
</section>
'''

def ico(path): return f'<span class="ico" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{path}</svg></span>'

def more(href, text): return f'<a class="more" href="{href}">{text} {ARROW}</a>'

# ------------------------------------------------------------------ pages
def home_faq():
    return [
        (T('Cosa fa Cutting Knots?', 'What does Cutting Knots do?'),
         T("Cutting Knots è il reparto tecnologico esterno delle aziende: AI, software e formazione per migliorare i processi di ogni reparto. Con Cutting Knots Enterprise realizziamo prodotti proprietari, progetti su misura e consulenza tecnologica; con Cutting Knots AI Academy formiamo le persone a usare l'intelligenza artificiale nel lavoro quotidiano.",
           'Cutting Knots is the external technology department for companies: AI, software and training to improve the processes of every department. With Cutting Knots Enterprise we deliver proprietary products, custom projects and technology consulting; with Cutting Knots AI Academy we train people to use artificial intelligence in their daily work.')),
        (T("Che differenza c'è tra Enterprise e AI Academy?", "What's the difference between Enterprise and AI Academy?"),
         T("Enterprise costruisce: prodotti, progetti su misura, consulenza e R&D. AI Academy forma: percorsi pratici per le persone e i team. Si parte dal bisogno: spesso la formazione fa emergere opportunità che diventano progetti con Enterprise.",
           'Enterprise builds: products, custom projects, consulting and R&D. AI Academy trains: hands-on paths for people and teams. We start from the need: training often brings out opportunities that become projects with Enterprise.')),
        (T('I vostri prodotti si possono già usare?', 'Can I already use your products?'),
         T('Dipende dal prodotto: FORMA Simplifier è in fase pilota, VIGIL è un prototipo che usa dati simulati, AIDA e ORION sono in sviluppo. Per ognuno indichiamo lo stato reale e cosa si può fare oggi.',
           'It depends on the product: FORMA Simplifier is in pilot, VIGIL is a prototype using simulated data, AIDA and ORION are in development. For each one we state its real status and what can be done today.')),
        (T("Che corsi sull'intelligenza artificiale fate?", 'What AI courses do you run?'),
         T("Quattro percorsi di AI Academy: AI Awareness, AI Productivity, AI Development e AI Department Development. Ogni percorso è costruito sulle attività reali dei tuoi reparti, in presenza, online o in workshop pratico.",
           "Four AI Academy paths: AI Awareness, AI Productivity, AI Development and AI Department Development. Each one is built on your departments' real work, in person, online or as a hands-on workshop.")),
        (T('Lavorate anche con le piccole imprese?', 'Do you work with small businesses too?'),
         T('Sì, con Cutting Knots Essentials: progetti mirati, gestionali su misura e automazioni essenziali, con tempi e investimenti contenuti.',
           'Yes, with Cutting Knots Essentials: focused projects, custom management tools and essential automations, with limited time and investment.')),
        (T('Come si comincia?', 'How do we start?'),
         T('Da una sfida reale della tua azienda. Ascoltiamo esigenze e criticità, individuiamo una possibile opportunità tecnologica e valutiamo insieme il primo passo. Rispondiamo entro due giorni lavorativi.',
           'From a real challenge in your company. We listen to your needs and pain points, find a possible technology opportunity and work out the first step together. We reply within two working days.')),
    ]

def page_home():
    title = T('Cutting Knots · AI, software e formazione', 'Cutting Knots · AI, software and training')
    desc = T('Cutting Knots è il tuo reparto tecnologico esterno: AI, software e formazione per migliorare i processi di ogni reparto, con Enterprise e AI Academy.',
             'Cutting Knots is your external technology department: AI, software and training to improve the processes of every department, with Enterprise and AI Academy.')
    faq = home_faq()
    ld = {"@context": "https://schema.org", "@graph": [org(), {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "Cutting Knots", "alternateName": ["CuttingKnots", "cuttingknots.com"], "inLanguage": ["it", "en"], "publisher": {"@id": f"{SITE}/#org"}}]
          + webpage('home', title, desc) + [faq_ld(faq, 'home')]}
    pre = '<link rel="preload" as="image" href="/img/horizon-1200.jpg" imagesrcset="/img/horizon-1200.jpg 1200w, /img/horizon-2400.jpg 2400w" imagesizes="100vw" fetchpriority="high">\n'
    body = f'''<main id="main" tabindex="-1">
<section class="scene" id="top" aria-label="{T('Introduzione', 'Introduction')}">
  <div class="pin">
    <img class="sky" src="/img/horizon-1200.jpg" srcset="/img/horizon-1200.jpg 1200w, /img/horizon-2400.jpg 2400w" sizes="100vw" alt="" fetchpriority="high">
    <div class="wrap copy">
      <p class="eyebrow">{T('Cutting Knots · il tuo reparto tecnologico esterno', 'Cutting Knots · your external technology department')}</p>
      <h1>{T('Tagliamo nodi. Costruiamo soluzioni.', 'We cut knots. We build solutions.')}</h1>
      <p class="sub">{T('AI, software e formazione per migliorare i processi di ogni reparto.', 'AI, software and training to improve the processes of every department.')}</p>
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
<section id="enterprise" class="sec ent">
  <div class="wrap stack">
    <p class="eyebrow">{T('Cutting Knots Enterprise · prodotti proprietari', 'Cutting Knots Enterprise · proprietary products')}</p>
    <h2 class="h2">{T('Oltre ai progetti su misura, sviluppiamo soluzioni proprietarie.', 'Beyond custom projects, we build our own solutions.')}</h2>
    <p class="lead">{T('Quattro prodotti per quattro esigenze, ognuno con il suo stato reale.', 'Four products for four needs, each with its real status.')}</p>
    {prod_cards()}
    <div class="acts" style="margin-top:8px"><a class="btn btn-white" href="{u('enterprise')}">{T('Scopri Cutting Knots Enterprise', 'Explore Cutting Knots Enterprise')}</a><a class="btn btn-ghost" href="{u('prodotti')}">{T('Schede dei prodotti', 'Product details')}</a></div>
  </div>
</section>

<section id="academy" class="sec">
  <div class="wrap stack">
    <p class="eyebrow" style="color:var(--accent-text)">Cutting Knots AI Academy</p>
    <h2 class="h2">{T('Formiamo partendo dai processi, non dagli <em>strumenti</em>.', 'We train from your processes, not from the <em>tools</em>.')}</h2>
    <p class="lead">{T("Quattro percorsi pratici per usare l'intelligenza artificiale nel lavoro quotidiano. Non è una scala obbligata: si parte da dove serve.", "Four hands-on paths to use artificial intelligence in daily work. It isn't a fixed ladder: you start where you need to.")}</p>
    {path_cards(compact=True)}
    <div class="acts" style="margin-top:8px">
      <a class="btn btn-ink" href="{u('academy')}">{T('Scopri AI Academy', 'Explore AI Academy')}</a>
      <a class="btn btn-soft" href="{mailto(T('AI Academy – percorso su misura', 'AI Academy – tailored path'))}">{T('Chiedi un percorso su misura', 'Ask for a tailored path')}</a>
    </div>
  </div>
</section>
''' + cases_block('sec alt') + method_block('sec') + collab_block('sec alt') + f'''
<section id="essentials"><div class="wrap"><p class="small"><span aria-hidden="true"></span>{T('Per le piccole imprese: progetti mirati, gestionali su misura e automazioni essenziali con', 'For small businesses: focused projects, custom management tools and essential automations with')}&nbsp;<a href="{u('small')}" style="font-weight:600">Cutting Knots Essentials</a></p></div></section>
'''
    return head('home', title, desc, ld, pre) + header('home') + body + faq_block(faq, T('Domande', 'Questions')) + close() + '</main>\n' + footer()

def steps(items):
    return '<ol class="steps">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in items) + '</ol>'

def page_enterprise():
    title = T('Cutting Knots Enterprise · Progetti, software e AI', 'Cutting Knots Enterprise · Projects, software and AI')
    desc = T('Prodotti proprietari, progetti su misura e competenze tecnologiche: soluzioni software, AI e automazione per le esigenze delle aziende.',
             'Proprietary products, custom projects and technology expertise: software, AI and automation solutions for company needs.')
    modes = [(T('Prodotti proprietari', 'Proprietary products'), T('Software sviluppati da Cutting Knots.', 'Software built by Cutting Knots.'), T('Il prodotto, con configurazione.', 'The product, configured.'), T('Demo, pilota, adozione.', 'Demo, pilot, adoption.'), '#prodotti'),
             (T('Progetti su misura', 'Custom projects'), T('Soluzioni progettate ad hoc per il cliente.', 'Solutions designed for the client.'), T('Un progetto, su preventivo.', 'A project, quoted.'), T('Analisi, sviluppo, integrazione.', 'Analysis, development, integration.'), '#progetti'),
             (T('Competenze tecnologiche', 'Technology expertise'), T('Tecnologie, sistemi e piattaforme conosciuti.', 'Technologies, systems and platforms we know.'), T('Consulenza e affiancamento.', 'Consulting and coaching.'), T('Consulting, R&D.', 'Consulting, R&D.'), '#casi')]
    mcards = ''.join(f'''<li class="card mode{" hl" if i == 0 else ""}"><p class="pnum">{i:02d}</p><h3>{a}</h3><dl><div><dt>{T('Cosa comprende', 'What it includes')}</dt><dd>{b}</dd></div><div><dt>{T('Cosa acquista il cliente', 'What the client buys')}</dt><dd>{c}</dd></div><div><dt>{T('Modalità', 'How')}</dt><dd>{d}</dd></div></dl><a class="more" href="{h}">{T('Vedi', 'See')} {ARROW}</a></li>''' for i, (a, b, c, d, h) in enumerate(modes, 1))
    probs = [(T('Informazioni disperse e documenti difficili da gestire', 'Scattered information and hard-to-manage documents'), T('Knowledge base, analisi documentale, interrogazione dei dati', 'Knowledge base, document analysis, data querying'), T('Informazioni trovate in pochi secondi, meno tempo perso a cercare', 'Information found in seconds, less time lost searching')),
             (T('Attività manuali e ripetitive', 'Manual, repetitive work'), T('Workflow, automazioni e agenti AI', 'Workflows, automations and AI agents'), T('Meno lavoro manuale, processi più efficienti', 'Less manual work, more efficient processes')),
             (T('Sistemi che non dialogano', "Systems that don't talk"), T('Integrazione e centralizzazione dei dati (ERP, PLM, API)', 'Data integration and centralisation (ERP, PLM, APIs)'), T('Dati allineati e nessuna discrepanza tra i sistemi', 'Aligned data and no mismatches between systems')),
             (T('Processi difficili da misurare', 'Processes that are hard to measure'), T('Computer vision, analisi dati, KPI', 'Computer vision, data analysis, KPIs'), T('Indicatori affidabili su cui prendere decisioni', 'Reliable indicators to base decisions on'))]
    rows = ''.join(f'<li class="prow"><div><span>{T("Problema", "Problem")}</span>{a}</div><div><span>{T("Possibile intervento", "Possible approach")}</span>{b}</div><div><span>{T("Beneficio atteso", "Expected benefit")}</span>{c}</div></li>' for a, b, c in probs)
    custom = [(T('Automazione documentale', 'Document automation'), T('Fatture, ordini e documenti registrati a mano.', 'Invoices, orders and documents recorded by hand.'), T('Estrazione automatica dei dati con OCR e AI, controllo e riconciliazione.', 'Automatic data extraction with OCR and AI, checks and reconciliation.'), T('Meno inserimenti manuali ed errori.', 'Fewer manual entries and errors.')),
              (T('Integrazione tra sistemi', 'Systems integration'), T('ERP, PLM e gestionali che non si parlano.', "ERP, PLM and business systems that don't talk."), T('Integrazione e flussi di dati automatici tra i sistemi.', 'Integration and automatic data flows between systems.'), T('Dati allineati, niente doppi inserimenti.', 'Aligned data, no double entry.')),
              (T('Applicazioni AI per attività operative', 'AI applications for operations'), T('Richieste interne, offerte e controlli che richiedono tempo.', 'Internal requests, quotes and checks that take time.'), T('Assistenti e agenti AI su misura per il reparto.', 'Assistants and AI agents built for the department.'), T('Risposte più rapide, persone su attività di valore.', 'Faster answers, people on valuable work.'))]
    ccards = ''.join(f'<li class="card"><h3>{a}</h3><dl><div><dt>{T("Problema", "Problem")}</dt><dd>{b}</dd></div><div><dt>{T("Soluzione", "Solution")}</dt><dd>{c}</dd></div><div><dt>{T("Beneficio atteso", "Expected benefit")}</dt><dd>{d}</dd></div></dl></li>' for a, b, c, d in custom)
    body = band('Cutting Knots Enterprise', T('Dai bisogni a soluzioni che <em>funzionano</em>.', 'From needs to solutions that <em>work</em>.'),
                T('Soluzioni software, AI e automazione per le esigenze delle aziende: prodotti proprietari, progetti su misura e competenze tecnologiche.', 'Software, AI and automation solutions for company needs: proprietary products, custom projects and technology expertise.'),
                f'<a class="btn btn-white" href="{mailto(T("Cutting Knots Enterprise – nuovo progetto", "Cutting Knots Enterprise – new project"))}">{T("Parliamo del vostro progetto", "Let’s talk about your project")}</a><a class="btn btn-ghost" href="#prodotti">{T("Vedi i prodotti", "See the products")}</a>')
    body += f'''<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Come arrivare alla soluzione', 'How to reach the solution')}</p>
    <h2 class="h2">{T('Tre modalità, un unico <em>interlocutore</em>.', 'Three ways, one <em>point of contact</em>.')}</h2>
    <ul class="grid g3">{mcards}</ul>
  </div>
</section>
<section class="sec alt">
  <div class="wrap stack">
    <p class="kicker">{T('Da dove partiamo', 'Where we start')}</p>
    <h2 class="h2">{T('Partiamo dal problema, non dalla <em>tecnologia</em>.', 'We start from the problem, not the <em>technology</em>.')}</h2>
    <ul class="ptable">{rows}</ul>
    <p class="lead"><b style="color:var(--fg)">{T("L'AI è uno strumento, non l'obiettivo.", 'AI is a tool, not the goal.')}</b></p>
  </div>
</section>
<section class="sec ent" id="prodotti">
  <div class="wrap stack">
    <p class="eyebrow">{T('Prodotti proprietari', 'Proprietary products')}</p>
    <h2 class="h2">{T('Quattro prodotti per quattro esigenze.', 'Four products for four needs.')}</h2>
    <p class="lead">{T('Per ognuno diciamo a che punto è e cosa si può fare oggi.', 'For each one we say where it stands and what can be done today.')}</p>
    {prod_cards()}
    {more(u('prodotti'), T('Tutti i dettagli dei prodotti', 'All product details'))}
  </div>
</section>
<section class="sec" id="progetti">
  <div class="wrap stack">
    <p class="kicker">{T('Progetti su misura · esempi', 'Custom projects · examples')}</p>
    <h2 class="h2">{T('Tre esempi di soluzioni <em>su misura</em>.', 'Three examples of <em>custom</em> solutions.')}</h2>
    <ul class="grid g3">{ccards}</ul>
  </div>
</section>
''' + cases_block('sec alt').replace(T('Casi applicativi · esperienze del team', 'Use cases · team experience'), T('Competenze tecnologiche · esperienze del team', 'Technology expertise · team experience'), 1) + method_block('sec') + collab_block('sec alt') + f'''<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Tecnologie su cui il team ha lavorato', 'Technologies our team has worked with')}</p>
    <ul class="chips">{''.join(f'<li>{t}</li>' for t in ['SAP', 'Teamcenter', 'Mendix', 'LLM', T('Agenti AI', 'AI agents'), 'RAG', 'OCR', 'Computer vision', 'SQL', 'API', 'MCP'])}</ul>
  </div>
</section>
'''
    ld = {"@context": "https://schema.org", "@graph": webpage('enterprise', title, desc)}
    return head('enterprise', title, desc, ld) + header('enterprise') + '<main id="main" tabindex="-1">\n' + body + close(T('Hai un problema da <em>risolvere</em>?', 'Got a problem to <em>solve</em>?'), T('Raccontaci la tua esigenza. Valutiamo insieme se una delle nostre soluzioni può rispondere al tuo bisogno oppure se serve un progetto su misura.', 'Tell us what you need. We assess together whether one of our solutions fits or a custom project is needed.'), T('Cutting Knots Enterprise – nuovo progetto', 'Cutting Knots Enterprise – new project'), T('Raccontaci la tua esigenza', 'Tell us what you need')) + '</main>\n' + footer()

def models(div):
    return [(T('Progetti mirati', 'Focused projects'), T('Interventi mirati, in tempi rapidi.', 'Targeted work, delivered quickly.')),
            (T('Gestionali su misura', 'Custom management tools'), T('Strumenti proporzionati alle esigenze.', 'Tools sized to your needs.')),
            (T('Automazioni essenziali', 'Essential automations'), T('Automazione delle attività ripetitive.', 'Automating repetitive tasks.'))]

def page_small():
    title = T('Cutting Knots Essentials · Soluzioni per piccole imprese', 'Cutting Knots Essentials · Solutions for small businesses')
    desc = T('Soluzioni mirate per piccole imprese, con tempi e investimenti contenuti: progetti mirati, gestionali su misura e automazioni essenziali.',
             'Focused solutions for small businesses, with limited time and investment: focused projects, custom management tools and essential automations.')
    ex = {T('Progetti mirati', 'Focused projects'): T('Per esempio un sito web, un e-commerce o il collegamento tra due strumenti che usate già.', 'For example a website, an online shop or connecting two tools you already use.'),
          T('Gestionali su misura', 'Custom management tools'): T('Prenotazioni, iscrizioni, magazzino o turni in un unico strumento, al posto di fogli e messaggi.', 'Bookings, sign-ups, stock or shifts in one tool, instead of spreadsheets and messages.'),
          T('Automazioni essenziali', 'Essential automations'): T('Dati copiati a mano, report e promemoria che si preparano da soli.', 'Data copied by hand, reports and reminders that prepare themselves.')}
    items = ''.join(f'<li class="card"><h3>{a}</h3><p>{b}</p><p>{ex[a]}</p></li>' for a, b in models('small'))
    how = [(T('Un preventivo chiaro', 'A clear quote'), T('Cosa facciamo, in quanto tempo e a che prezzo, prima di cominciare.', 'What we do, how long it takes and what it costs, before we start.')),
           (T('Lo stesso metodo', 'The same method'), T("Capire, integrare, costruire e accompagnarvi verso l'autonomia, in proporzione.", 'Understand, integrate, build and guide you to independence, in proportion.')),
           (T('Autonomi dopo il rilascio', 'Independent after launch'), T('Vi lasciamo in grado di aggiornare contenuti e dati da soli.', 'We leave you able to update content and data yourselves.'))]
    body = band('Cutting Knots Essentials', T('Soluzioni <em>mirate</em> per piccole imprese.', '<em>Focused</em> solutions for small businesses.'),
                T('Tempi e investimenti contenuti, per togliere il nodo che vi fa perdere più tempo.', 'Limited time and investment, to remove the knot that costs you the most time.'),
                f'<a class="btn btn-white" href="{mailto("Cutting Knots Essentials – " + T("richiesta", "enquiry"))}">{T("Chiedi un preventivo", "Ask for a quote")}</a>', 'small')
    body += f'''<section class="sec">
  <div class="wrap stack">
    <h2 class="kicker">{T('Cosa facciamo', 'What we do')}</h2>
    <ul class="grid g3">{items}</ul>
  </div>
</section>
<section class="sec alt">
  <div class="wrap stack">
    <h2 class="kicker">{T('Come lavoriamo', 'How we work')}</h2>
    <ul class="grid g3">{''.join(f'<li class="card"><h3>{a}</h3><p>{b}</p></li>' for a, b in how)}</ul>
    <p class="note">{T('Per progetti più grandi o integrati con i sistemi aziendali, guardate', 'For larger projects, or ones integrated with company systems, see')} <a href="{u('enterprise')}">Cutting Knots Enterprise</a>.</p>
  </div>
</section>
'''
    ld = {"@context": "https://schema.org", "@graph": webpage('small', title, desc)}
    return head('small', title, desc, ld) + header('small') + '<main id="main" tabindex="-1">\n' + body + close(T('Raccontateci cosa vi serve.', 'Tell us what you need.')) + '</main>\n' + footer()

def page_prodotti():
    title = T('Prodotti · Cutting Knots Enterprise', 'Products · Cutting Knots Enterprise')
    desc = T('VIGIL, FORMA Simplifier, AIDA e ORION: a chi servono, cosa fanno oggi, a che punto sono e qual è il prossimo passo.',
             "VIGIL, FORMA Simplifier, AIDA and ORION: who they're for, what they do today, where they stand and what comes next.")
    leg = ''.join(f'<li><b>{a}</b>{b}</li>' for a, b in stages())
    secs = ''
    for p in products():
        stg = ''.join(f'<li{" aria-current=\"step\"" if i + 1 == p["stage"] else ""}>{s[0]}</li>' for i, s in enumerate(stages()))
        name = (f'<h2><img src="/img/forma-simplifier-colore.svg" alt="" width="200" height="34" style="height:34px;width:auto" class="logo-ink"><img src="{p["logo"]}" alt="" width="200" height="34" style="height:34px;width:auto" class="logo-ink-dark"><span class="sr">{p["name"]}</span></h2>'
                if p.get('logo') else f'<h2>{p["name"]}</h2>')
        extra = ''
        if p.get('flow'):
            extra += '<ol class="iflow">' + ''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in p['flow']) + '</ol>'
        if p.get('metrics'):
            extra += '<div class="metrics">' + ''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in p['metrics']) + f'</div><p class="subj">{p["mnote"]}</p>'
        if p.get('img2'):
            extra += f'<figure class="shot"><img src="{p["img2"]}" alt="{esc(p["cap2"])}" width="{p["w2"]}" height="{p["h2"]}" loading="lazy"><figcaption>{esc(p["cap2"])}</figcaption></figure>'
        secs += f'''<article class="pd" id="{p['id']}">
  <div class="stack" style="gap:14px">
    <p class="cat">{p['cat']}</p>{name}{f'<p class="former">{p["former"]}</p>' if p.get('former') else ''}
    <ol class="stages" aria-label="{T('Stato', 'Status')}">{stg}</ol>
    <dl><div><dt>{T('A chi serve', "Who it's for")}</dt><dd>{p['who']}</dd></div><div><dt>{T('Il problema', 'The problem')}</dt><dd>{p['problem']}</dd></div>
      <div><dt>{T('Cosa fa oggi', 'What it does today')}</dt><dd>{p['today']}</dd></div><div><dt>{T('Prossimo passo', 'Next step')}</dt><dd>{p['next']}</dd></div></dl>
    <div class="note"><strong>{T('Cosa puoi fare oggi', 'What you can do today')}</strong> · {p['can']}</div>
    <div class="acts"><a class="btn btn-ink" href="{mailto(p['subj'])}">{p['cta']}</a></div>
  </div>
  <div class="stack" style="gap:14px">{prod_fig(p, 'shot')}{extra}</div>
</article>'''
    body = band('Cutting Knots Enterprise', T('Quattro prodotti per quattro <em>esigenze</em>.', 'Four products for four <em>needs</em>.'),
                T('Software sviluppati da Cutting Knots, con configurazione. Si parte da una demo, poi un pilota e l\'adozione. Per ognuno trovi a che punto è e cosa si può fare oggi.',
                  "Software built by Cutting Knots, configured for you. It starts with a demo, then a pilot and adoption. For each one you'll find where it stands and what can be done today."), cls='small')
    body += f'''<section class="sec" style="padding-bottom:0">
  <div class="wrap stack">
    <p class="kicker">{T('Come leggere lo stato', 'How to read the status')}</p>
    <ul class="legend">{leg}</ul>
  </div>
</section>
<section class="sec" style="padding-top:24px"><div class="wrap">{secs}</div></section>
'''
    apps = [{"@type": "SoftwareApplication", "name": p['name'], "description": p['short'], "applicationCategory": "BusinessApplication",
             "url": f"{SITE}{u('prodotti')}#{p['id']}", "publisher": {"@id": f"{SITE}/#org"}} for p in products()]
    ld = {"@context": "https://schema.org", "@graph": webpage('prodotti', title, desc) + apps}
    return head('prodotti', title, desc, ld) + header('prodotti') + '<main id="main" tabindex="-1">\n' + body + close() + '</main>\n' + footer()

def page_esperienze():
    title = T('Esperienze · Cutting Knots', 'Experience · Cutting Knots')
    desc = T('Progetti del team in automotive, archivi documentali, ricerca e sviluppo, sanità ed eventi: problema, intervento, tecnologie e risultato.',
             'Team projects in automotive, document archives, R&D, healthcare and events: problem, approach, technologies and result.')
    cards = ''
    for e in experiences():
        cards += f'''<li class="xpc" id="{e['id']}"><span class="sector">{e['sector']}</span><h2>{e['title']}</h2>
      <dl><div><dt>{T('Contesto', 'Context')}</dt><dd>{e['ctx']}</dd></div><div><dt>{T('Problema', 'Problem')}</dt><dd>{e['prob']}</dd></div>
      <div><dt>{T('Intervento', 'What was done')}</dt><dd>{e['did']}</dd></div>{f'<div><dt>{T("Tecnologie", "Technologies")}</dt><dd>{e["tech"]}</dd></div>' if e.get('tech') else ''}<div><dt>{T('Risultato', 'Result')}</dt><dd>{e['res']}</dd></div></dl>
      {f'<small>{e["note"]}</small>' if e['note'] else ''}</li>'''
    body = band(T('Esperienze del team', 'Team experience'), T('Competenze già applicate sul <em>campo</em>.', 'Skills already applied in the <em>field</em>.'),
                T('Progetti realizzati dalle persone del team, in automotive, archivi documentali, ricerca e sviluppo, sanità ed eventi.', 'Projects delivered by people on our team, across automotive, document archives, R&D, healthcare and events.'), cls='small')
    body += f'''<section class="sec">
  <div class="wrap stack">
    <p class="note">{T('Questi progetti sono stati realizzati in <strong>precedenti realtà lavorative</strong>: non sono clienti né progetti commissionati a Cutting Knots. Li mostriamo perché raccontano cosa sappiamo fare.',
                       'These projects were delivered in <strong>previous roles</strong>: they are not Cutting Knots clients or commissions. We show them because they tell you what we can do.')}</p>
    <ul class="xps">{cards}</ul>
    <p class="subj">{T('Altre esperienze del team: automazione, test automatici, web app, AI multimodale.', 'Other team experience: automation, automated testing, web apps, multimodal AI.')}</p>
  </div>
</section>
'''
    ld = {"@context": "https://schema.org", "@graph": webpage('esperienze', title, desc)}
    return head('esperienze', title, desc, ld) + header('esperienze') + '<main id="main" tabindex="-1">\n' + body + close() + '</main>\n' + footer()

SKILL_ICONS = ['<path d="M8 6l-6 6 6 6M16 6l6 6-6 6"/>',
               '<rect x="5" y="5" width="14" height="14" rx="3"/><path d="M9 1v4M15 1v4M9 19v4M15 19v4M1 9h4M1 15h4M19 9h4M19 15h4"/><path d="M9.5 9.5h5v5h-5z"/>',
               '<rect x="2" y="3" width="8" height="8" rx="2"/><rect x="14" y="13" width="8" height="8" rx="2"/><path d="M6 11v4a2 2 0 0 0 2 2h6M18 13V9a2 2 0 0 0-2-2h-6"/>',
               '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>']

def page_chi():
    title = T('Chi siamo · Cutting Knots', 'About · Cutting Knots')
    desc = T("Cutting Knots è il reparto tecnologico esterno delle aziende: AI, software e formazione, dall'idea alla soluzione, con un unico team.",
             'Cutting Knots is the external technology department for companies: AI, software and training, from idea to solution, with one team.')
    facts = [(T('Cosa facciamo', 'What we do'), T('AI e automazione, software e integrazione, competenze e formazione', 'AI and automation, software and integration, skills and training')),
             (T('Dove ha lavorato il team', 'Where our team has worked'), T('Automotive, automazione industriale, industria 4.0 e 5.0, sanità, eventi, ricerca, banca, finanza, servizi B2B e B2C', 'Automotive, industrial automation, Industry 4.0 and 5.0, healthcare, events, research, banking, finance, B2B and B2C services')),
             (T('Come', 'How'), T("Su un singolo progetto o al fianco dell'azienda nel tempo", 'On a single project or alongside the company over time'))]
    skills = [(T('Sviluppo software e low-code', 'Software and low-code development'), T('Applicazioni web, piattaforme e sviluppo low-code con Mendix.', 'Web applications, platforms and low-code development with Mendix.')),
              (T('Intelligenza artificiale', 'Artificial intelligence'), T('Agenti AI, LLM e RAG, analisi documentale, OCR e computer vision.', 'AI agents, LLMs and RAG, document analysis, OCR and computer vision.')),
              (T('Integrazione di sistemi', 'Systems integration'), T('Integrazione di ERP, PLM e sistemi aziendali, anche via API.', 'Integrating ERP, PLM and business systems, including via APIs.')),
              (T('Formazione', 'Training'), T("Percorsi AI Academy per usare l'AI nel lavoro di ogni giorno.", 'AI Academy paths to use AI in daily work.'))]
    origins = [(T('Specialisti', 'Specialists'), T('Senior developer, AI engineer, solution architect e ricercatori con competenze complementari.', 'Senior developers, AI engineers, solution architects and researchers with complementary skills.')),
               (T('Competenze', 'Skills'), T('Software, AI, integrazione e formazione in un unico team.', 'Software, AI, integration and training in one team.')),
               (T('Esperienza', 'Experience'), T('Esperienze maturate su progetti concreti in diversi settori.', 'Experience built on real projects across many sectors.')),
               (T('Coordinamento', 'Coordination'), T("Un referente unico, dall'idea alla soluzione.", 'One point of contact, from idea to solution.'))]
    body = band(T('Chi siamo', 'About'), T('Il tuo reparto tecnologico <em>esterno</em>.', 'Your external technology <em>department</em>.'),
                T("AI, software e formazione per migliorare i processi di ogni reparto. Dall'idea alla soluzione.", 'AI, software and training to improve the processes of every department. From idea to solution.'), cls='small')
    body += f'''<section class="sec">
  <div class="wrap stack">
    <h2 class="h2">{T('Tagliamo nodi. Costruiamo <em>soluzioni</em>.', 'We cut knots. We build <em>solutions</em>.')}</h2>
    <p class="lead">{T('Cutting Knots vuol dire «tagliare i nodi». Siamo il reparto tecnologico esterno delle aziende, con Cutting Knots Enterprise per progetti, software e AI, Cutting Knots AI Academy per la formazione e Cutting Knots Essentials per le piccole imprese.', 'Cutting Knots is the external technology department for companies, with Cutting Knots Enterprise for projects, software and AI, Cutting Knots AI Academy for training and Cutting Knots Essentials for small businesses.')}</p>
    <p class="lead">{T("Ogni reparto ha processi da migliorare: un'attività fatta a mano da anni, due sistemi che non si parlano, dati sparsi in troppi posti. Partiamo dal problema, non dalla tecnologia, e prima di sviluppare valutiamo se esiste già una soluzione adatta.", "Every department has processes to improve: a task done by hand for years, two systems that don't talk, data spread across too many places. We start from the problem, not the technology, and before building we check whether a suitable solution already exists.")}</p>
    <ul class="grid g3" style="margin-top:12px">{''.join(f'<li class="card"><p class="kicker">{a}</p><h3>{b}</h3></li>' for a, b in facts)}</ul>
  </div>
</section>
<section class="sec alt">
  <div class="wrap stack">
    <p class="kicker">{T('Le nostre origini', 'Our origins')}</p>
    <h2 class="h2">{T('Competenze diverse, un <em>unico team</em>.', 'Different skills, <em>one team</em>.')}</h2>
    <ul class="pillars">{''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in origins)}</ul>
    <div class="skills-wrap">
      <div><h3 class="sub-k" style="margin-top:0">{T('Cosa sappiamo fare', 'What we can do')}</h3>
        <p class="skills-lead">{T('Quattro competenze nello stesso team, per seguire un progetto dall\'idea alla soluzione.', 'Four skills in the same team, to follow a project from idea to solution.')}</p></div>
      <ul class="skills">{''.join(f'<li>{ico(i)}<div><h4>{a}</h4><p>{b}</p></div></li>' for i, (a, b) in zip(SKILL_ICONS, skills))}</ul>
    </div>
    {more(u('esperienze'), T('Vedi i progetti del team', "See the team's projects"))}
  </div>
</section>
''' + method_block('sec', T('Come lavoriamo', 'How we work'))
    ld = {"@context": "https://schema.org", "@graph": webpage('chi', title, desc)}
    return head('chi', title, desc, ld) + header('chi') + '<main id="main" tabindex="-1">\n' + body + close() + '</main>\n' + footer()

def page_contatti():
    title = T('Contatti · Cutting Knots', 'Contact · Cutting Knots')
    desc = T('Scrivete a info@cuttingknots.com per un progetto, un percorso di formazione AI o uno dei nostri prodotti. Rispondiamo entro due giorni lavorativi.',
             'Write to info@cuttingknots.com about a project, an AI training path or one of our products. We reply within two working days.')
    topics = [('Cutting Knots Enterprise', T('Cutting Knots Enterprise – nuovo progetto', 'Cutting Knots Enterprise – new project'), T('Un progetto su misura, una consulenza, R&D o una partnership continuativa', 'A custom project, consulting, R&D or an ongoing partnership')),
              ('Cutting Knots AI Academy', T('AI Academy – percorso su misura', 'AI Academy – tailored path'), T('Un percorso di formazione AI per i tuoi team', 'An AI training path for your teams')),
              ('Cutting Knots Essentials', 'Cutting Knots Essentials – ' + T('richiesta', 'enquiry'), T('Una soluzione mirata per una piccola impresa', 'A focused solution for a small business'))]
    topics += [(p['name'], p['subj'], stages()[p['stage'] - 1][0]) for p in products()]
    tl = ''.join(f'<li class="card" style="padding:18px 20px;gap:4px"><a class="more" style="min-height:0" href="{mailto(s)}">{n} {ARROW}</a><p style="font-size:14px">{d}</p></li>' for n, s, d in topics)
    what = [(T('Cosa fate', 'What you do'), T('Il settore, il reparto e quante persone sono coinvolte.', 'Your sector, the department and how many people are involved.')),
            (T("Dov'è il nodo", 'Where the knot is'), T('Il passaggio che richiede più tempo o crea più errori.', 'The step that takes the most time or causes the most errors.')),
            (T('Cosa vorreste', "What you'd like"), T('Come sarebbe la giornata se il problema non ci fosse più.', 'What the day would look like without the problem.'))]
    body = band(T('Contatti', 'Contact'), T('Individuiamo insieme la prossima <em>opportunità</em>.', "Let's find your next <em>opportunity</em> together."),
                T('Partiamo da una sfida reale della tua azienda. Rispondiamo entro due giorni lavorativi.', 'We start from a real challenge in your company. We reply within two working days.'), cls='small')
    body += close(T('Scriveteci', 'Write to us'), T('Una persona del team vi risponde entro due giorni lavorativi.', 'A person from the team replies within two working days.')).replace('style="padding-top:24px"', '')
    body += f'''<section class="sec alt">
  <div class="wrap stack">
    <p class="kicker">{T("L'oggetto dell'email è già pronto", 'The email subject is ready')}</p>
    <h2 class="h2">{T('Di cosa volete parlarci?', 'What would you like to talk about?')}</h2>
    <ul class="grid g3">{tl}</ul>
  </div>
</section>
<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Il primo passo', 'The first step')}</p>
    <h2 class="h2">{T('Tre righe bastano.', 'Three lines are enough.')}</h2>
    <ul class="grid g3">{''.join(f'<li class="card"><h3>{a}</h3><p>{b}</p></li>' for a, b in what)}</ul>
    <p class="kicker" style="margin-top:20px">{T('Cosa succede dopo', 'What happens next')}</p>
    {timeline([(T('Ascoltiamo', 'We listen'), T('Le esigenze e le criticità.', 'To your needs and pain points.'), ''), (T('Individuiamo', 'We identify'), T('Una possibile opportunità tecnologica.', 'A possible technology opportunity.'), ''), (T('Valutiamo insieme', 'We assess together'), T('Il primo passo da compiere.', 'The first step to take.'), '')], 't3')}
    <p>{T('Ci trovate anche su', 'You can also find us on')} <a href="{LINKEDIN}" rel="noopener">LinkedIn</a>.</p>
  </div>
</section>
'''
    ld = {"@context": "https://schema.org", "@graph": webpage('contatti', title, desc)}
    return head('contatti', title, desc, ld) + header('contatti') + '<main id="main" tabindex="-1">\n' + body + '</main>\n' + footer()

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
    <p class="kicker">{T('Dove interveniamo', 'Where we step in')}</p>
    <h2 class="h2">{T('Ogni reparto ha processi da <em>migliorare</em>.', 'Every department has processes to <em>improve</em>.')}</h2>
    <p class="lead">{T('Esempi di ciò che possiamo costruire su misura: soluzioni da progettare insieme, non prodotti a catalogo.', "Examples of what we can build for you: solutions designed together, not catalogue products.")}</p>
    <ul class="depts">{cards}</ul>
  </div>
</section>
'''

def cases_block(cls='sec'):
    C = [('sap-teamcenter', 'Automotive', T('10 giorni/uomo', '10 person-days'), T('al mese risparmiati', 'saved every month'), T('SAP e Teamcenter collegati, con scambio di dati automatico, nella gestione dei test e dei componenti per lo sviluppo dei veicoli.', 'SAP and Teamcenter connected with automatic data exchange, in managing tests and components for vehicle development.'), 'ERP · PLM'),
         ('archivi', T('Archivi documentali', 'Document archives'), T('~75.000 documenti', '~75,000 documents'), T('in una settimana', 'in one week'), T('Gestiti e analizzati con OCR, agenti AI e ricerca web, contro circa 7 anni di lavoro manuale di una persona.', 'Handled and analysed with OCR, AI agents and web search, against about 7 years of manual work for one person.'), T('AI sui documenti', 'AI on documents')),
         ('sql', T('Ricerca e sviluppo', 'Research and development'), T('Anche un junior', 'Even a junior'), T('lavora in autonomia', 'works independently'), T('Domande in linguaggio comune al database, risposte chiare: prima serviva un senior, ora le risposte sono molto più rapide.', 'Plain-language questions to the database, clear answers: it used to need a senior, now answers are much faster.'), T('AI sui dati', 'AI on data'))]
    cards = ''.join(f'''<li class="case"><p class="tag">{s}</p><p class="big">{a}</p><p class="bigsub">{b}</p><p>{d}</p><p class="case-k">{k}</p><a class="more" href="{u('esperienze')}#{id}">{T('Il caso', 'The case')} {ARROW}</a></li>''' for id, s, a, b, d, k in C)
    return f'''<section class="{cls}" id="casi">
  <div class="wrap stack">
    <p class="kicker">{T('Casi applicativi · esperienze del team', 'Use cases · team experience')}</p>
    <h2 class="h2">{T('Competenze già applicate in contesti <em>complessi</em>.', 'Skills already applied in <em>complex</em> settings.')}</h2>
    <ul class="cases">{cards}</ul>
    <p class="subj">{T('Progetti realizzati dal team in precedenti realtà lavorative. Altre esperienze: sanità e software medicale, eventi, automazione, test automatici, web app, AI multimodale.', 'Projects delivered by the team in previous roles. Other experience: healthcare and medical software, events, automation, automated testing, web apps, multimodal AI.')}</p>
  </div>
</section>
'''

def collab_block(cls='sec'):
    start = [(T('Progetto singolo', 'Single project'), T('su preventivo', 'quoted')),
             (T('Pacchetto di consulenza', 'Consulting package'), T('obiettivi e risultati definiti', 'defined goals and results')),
             (T('Pacchetto di formazione', 'Training package'), T('standard o personalizzato', 'standard or tailored'))]
    return f'''<section class="{cls}" id="collaborazione">
  <div class="wrap stack">
    <p class="kicker">{T('Come collaboriamo', 'How we work together')}</p>
    <h2 class="h2">{T('Si parte da un progetto. Poi si <em>cresce insieme</em>.', 'It starts with a project. Then we <em>grow together</em>.')}</h2>
    <div class="collab">
      <div class="card"><p class="tag">{T('Punto di partenza', 'Starting point')}</p><h3>{T('Un primo progetto, su un problema concreto', 'A first project, on a concrete problem')}</h3>
        <p>{T('Obiettivi, perimetro e risultati si concordano prima di iniziare.', 'Goals, scope and results are agreed before we start.')}</p>
        <ul class="starts">{''.join(f'<li><b>{a}</b> · {b}</li>' for a, b in start)}</ul></div>
      <div class="collab-arrow" aria-hidden="true">{ARROW}</div>
      <div class="card hl"><p class="tag">{T("L'evoluzione naturale", 'The natural next step')}</p><h3>{T('Partnership continuativa di tecnologia, ricerca e sviluppo', 'Ongoing technology, research and development partnership')}</h3>
        <p>{T("Cutting Knots diventa un'estensione delle capacità tecnologiche interne: valutazione delle opportunità, studi di fattibilità, prototipi, supporto tecnico.", "Cutting Knots becomes an extension of your in-house technology capacity: assessing opportunities, feasibility studies, prototypes, technical support.")}</p>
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
             T('Le prime soluzioni AI sviluppate dal tuo team tecnico.', 'The first AI solutions built by your own technical team.'), False),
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
    title = T('Cutting Knots AI Academy · Formazione AI su misura', 'Cutting Knots AI Academy · Tailored AI training')
    desc = T("Percorsi pratici per usare l'intelligenza artificiale nel lavoro quotidiano: AI Awareness, AI Productivity, AI Development e AI Department Development.",
             'Hands-on paths to use artificial intelligence in daily work: AI Awareness, AI Productivity, AI Development and AI Department Development.')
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
    body = band('Cutting Knots AI Academy', T("Dalle competenze AI all'applicazione in <em>azienda</em>.", 'From AI skills to real use in the <em>company</em>.'),
                T("Percorsi pratici per aiutare persone e organizzazioni a utilizzare l'intelligenza artificiale nel lavoro quotidiano.", 'Hands-on paths that help people and organisations use artificial intelligence in their daily work.'),
                f'<a class="btn btn-white" href="{mailto(T("AI Academy – percorso su misura", "AI Academy – tailored path"))}">{T("Chiedi un percorso su misura", "Ask for a tailored path")}</a><a class="btn btn-ghost" href="#percorsi">{T("Vedi i percorsi", "See the paths")}</a>')
    body += f'''<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Perché ora', 'Why now')}</p>
    <h2 class="h2">{T("Avere accesso all'AI non significa saperla <em>utilizzare</em>.", "Having access to AI doesn't mean knowing how to <em>use</em> it.")}</h2>
    <div class="why">
      <ol class="pillars num three">{''.join(f'<li><span>{i:02d}</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(why, 1))}</ol>
      <div class="card today"><p class="tag">{T('Cosa succede oggi', 'What happens today')}</p><ul class="ticks">{''.join(f'<li>{t}</li>' for t in today)}</ul>
        <p><b>{T('Chi si muove prima avanza più velocemente dei concorrenti.', 'Those who move first get ahead of competitors faster.')}</b></p></div>
    </div>
  </div>
</section>
<section class="sec alt">
  <div class="wrap stack">
    <p class="kicker">{T("Dove si ferma l'adozione", 'Where adoption stalls')}</p>
    <h2 class="h2">{T("Tre ostacoli frenano l'AI in <em>azienda</em>.", 'Three obstacles hold AI back in the <em>company</em>.')}</h2>
    <ul class="grid g3">{''.join(f'<li class="card"><h3>{a}</h3><p>{b}</p><p class="conseq"><span>{T("Conseguenza", "Consequence")}</span>{c}</p></li>' for a, b, c in obst)}</ul>
    <p class="lead"><b style="color:var(--fg)">{T('La formazione funziona quando parte dalle attività reali delle persone.', "Training works when it starts from people's real work.")}</b></p>
  </div>
</section>
<section class="sec">
  <div class="wrap stack">
    <p class="kicker">{T('Il nostro metodo formativo', 'Our training method')}</p>
    <h2 class="h2">{T('Formiamo partendo dai processi, non dagli <em>strumenti</em>.', 'We train from your processes, not from the <em>tools</em>.')}</h2>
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
    <h2 class="h2">{T('Ogni percorso è costruito su <em>misura</em>.', 'Every path is <em>tailored</em>.')}</h2>
    <div class="tailor">
      <ul class="defs">{''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in [(T('Contenuti', 'Content'), T('Costruiti sulle attività reali dei tuoi reparti.', "Built on your departments' real work.")), (T('Formato', 'Format'), T('In presenza, online o in workshop pratico.', 'In person, online or as a hands-on workshop.')), (T('Durata e gruppo', 'Length and group'), T('Decisi insieme, in base agli obiettivi.', 'Decided together, based on the goals.'))])}
        <li class="defs-note">{T('Si parte da un incontro: capiamo come lavorano i tuoi team e proponiamo il percorso.', 'It starts with a meeting: we learn how your teams work and propose the path.')}</li></ul>
      <div class="card example"><p class="tag">{T('Un esempio di percorso', 'An example path')}</p><h3>{T('Ufficio amministrativo e commerciale', 'Administration and sales office')}</h3>
        <dl>{''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in [(T("L'esigenza", 'The need'), T("Troppo tempo su offerte, solleciti e report. Ognuno usa l'AI a modo suo.", 'Too much time on quotes, reminders and reports. Everyone uses AI their own way.')), (T('Il percorso', 'The path'), T('AI Awareness per tutto l\'ufficio, poi AI Productivity sulle attività scelte insieme.', 'AI Awareness for the whole office, then AI Productivity on tasks chosen together.')), (T('In aula', 'In class'), T('Si lavora su offerte, email e report veri dell\'ufficio, non su esempi generici.', "Work on the office's real quotes, email and reports, not generic examples.")), (T('Cosa resta', 'What stays'), T("Istruzioni per l'AI pronte da riusare, regole sui dati e una lista delle prossime attività da affrontare.", 'Reusable AI instructions, data rules and a list of the next tasks to tackle.'))])}</dl></div>
    </div>
  </div>
</section>
<section class="sec alt">
  <div class="wrap stack">
    <p class="kicker">{T('Dopo la formazione', 'After the training')}</p>
    <h2 class="h2">{T('Le competenze crescono. Le opportunità diventano <em>progetti</em>.', 'Skills grow. Opportunities become <em>projects</em>.')}</h2>
    <ol class="flow">{''.join(f'<li>{f}</li>' for f in flow)}</ol>
    <p class="lead">{T("Si inizia dalla formazione. Dal percorso esce una lista di attività da affrontare con l'AI: le più complesse diventano progetti, e lì ti affianca", "It starts with training. The path produces a list of tasks to tackle with AI: the most complex become projects, and that's where")} <a href="{u('enterprise')}">Cutting Knots Enterprise</a>{T('.', ' steps in.')}</p>
  </div>
</section>
'''
    ld = {"@context": "https://schema.org", "@graph": webpage('academy', title, desc)}
    return head('academy', title, desc, ld) + header('academy') + '<main id="main" tabindex="-1">\n' + body + close(T('Quali competenze AI servono oggi alla tua <em>azienda</em>?', 'Which AI skills does your <em>company</em> need today?'), T('Raccontaci come lavorano i tuoi team: costruiamo insieme un percorso su misura per contenuti, formato e durata.', 'Tell us how your teams work: together we build a path tailored in content, format and length.'), T('AI Academy – percorso su misura', 'AI Academy – tailored path'), T('Costruiamo il tuo percorso', "Let's build your path")) + '</main>\n' + footer()

PAGES = {'home': page_home, 'enterprise': page_enterprise, 'academy': page_academy, 'small': page_small,
         'prodotti': page_prodotti, 'esperienze': page_esperienze, 'chi': page_chi, 'contatti': page_contatti}

def out_file(path):
    if path == '/': return 'index.html'
    return path.strip('/') + '.html'

def main():
    global L
    for f in ('site.css', 'site.js'):
        shutil.copy(os.path.join(SRC, f), os.path.join(ROOT, f))
    for lang in ('it', 'en'):
        L = lang
        for key, fn in PAGES.items():
            p = os.path.join(ROOT, out_file(u(key)))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'w').write(fn())
    open(os.path.join(ROOT, '404.html'), 'w').write(page_404())
    # sitemap with language alternates
    rows = []
    for key in PAGES:
        it, en = URL[key]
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
    L = 'it'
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
- [AI Academy](https://www.cuttingknots.com/en/ai-academy): why now, obstacles, training method, the four paths, tailoring, what comes after
- [Essentials](https://www.cuttingknots.com/en/essentials): focused solutions for small businesses
- [Products](https://www.cuttingknots.com/products): VIGIL, FORMA Simplifier, AIDA and ORION with status and next step
- [Experience](https://www.cuttingknots.com/experience): team projects with problem, approach, technologies and result
- [About](https://www.cuttingknots.com/about): the team, its skills, sectors and method
- [Contact](https://www.cuttingknots.com/contact): email and what to write

## Pagine (italiano)
- [Home](https://www.cuttingknots.com/): dove interveniamo, le divisioni, i prodotti, AI Academy, casi, metodo, domande e contatti
- [Enterprise](https://www.cuttingknots.com/enterprise): tre modalità, si parte dal problema, prodotti, progetti su misura, competenze, metodo, collaborazione
- [AI Academy](https://www.cuttingknots.com/ai-academy): perché ora, ostacoli, metodo formativo, i quattro percorsi, su misura, dopo la formazione
- [Essentials](https://www.cuttingknots.com/essentials): soluzioni mirate per piccole imprese
- [Prodotti](https://www.cuttingknots.com/prodotti): VIGIL, FORMA Simplifier, AIDA e ORION con stato e prossimo passo
- [Esperienze](https://www.cuttingknots.com/esperienze): progetti del team con problema, intervento, tecnologie e risultato
- [Chi siamo](https://www.cuttingknots.com/chi-siamo): il team, le competenze, i settori e il metodo
- [Contatti](https://www.cuttingknots.com/contatti): email e cosa scrivere

## Optional
- [Sitemap](https://www.cuttingknots.com/sitemap.xml)
'''

if __name__ == '__main__':
    main()
