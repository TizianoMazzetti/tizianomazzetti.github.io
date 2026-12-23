"""Curriculum: scrive cv.html e lo stampa in PDF con Chrome. Uso: python crea.py [uscita.pdf]
Griglia in punti: fascia sinistra 0-248 (asse 124), testo a 36; colonna destra 272-571.
Si impagina a scala K e si riduce alla fine: Chrome arrotonda al pixel, e cosi' lo scarto diventa invisibile.
Le intestazioni delle due colonne stanno sempre alla stessa altezza (liste RIGHE)."""
import math, os, re, subprocess, sys, tempfile
Q = os.path.dirname(os.path.abspath(__file__)); W, H, S = 595.276, 841.89, 248
SITO = 'https://tizianomazzetti.github.io'
RIGHE = {1: (148, 278, 534), 2: (148, 386)}; BARRA = 26; STACCO = 12; K = 8

def esagoni():
    R = 17; h = R * math.sqrt(3); P = lambda c, r=R: ' '.join(f'{c[0]+r*math.cos(k*math.pi/3):.3f},{c[1]+r*math.sin(k*math.pi/3):.3f}' for k in range(6))
    C = lambda i, j: (W - 1.5 * R * i, h * (j + (i % 2) / 2))
    v = lambda c, k: (c[0] + R * math.cos(k * math.pi / 3), c[1] + R * math.sin(k * math.pi / 3))
    s = ''.join(f'<polygon points="{P(C(*c))}" stroke-width=".7"/>' for c in [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (0, 2), (2, 1)])
    s += ''.join(f'<polygon points="{P(C(*c), R*.6)}" stroke-width=".6" opacity=".45"/>' for c in [(1, 1), (2, 1), (0, 1)])
    for t in ([v(C(2, 0), 2), v(C(2, 0), 1), v(C(1, 0), 2), v(C(1, 0), 1), v(C(0, 1), 4 - 1), v(C(0, 1), 2), v(C(0, 1), 1)],):
        s += '<polyline points="' + ' '.join(f'{x:.3f},{y:.3f}' for x, y in t) + '" stroke-width="1.7"/>'
        s += ''.join(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="2.4" fill="#6499e9" stroke="none"/>' for x, y in t[::2])
    g = f'<g fill="none" stroke="#6499e9">{s}</g>'
    return g + f'<g transform="rotate(180 {W/2} {H/2})">{g}</g>'

def circuito():
    vie = [[(0, 16), (36, 16), (52, 32), (52, 52)], [(0, 28), (24, 28), (36, 40), (36, 88)], [(0, 40), (8, 40), (20, 52), (20, 124)],
           [(64, 0), (64, 12), (80, 28)], [(80, 112), (60, 132)], [(0, 116), (8, 124), (8, 136)]]
    s = ''.join('<polyline points="' + ' '.join(f'{x},{y}' for x, y in v) + '"/>' + f'<circle cx="{v[-1][0]}" cy="{v[-1][1]}" r="2.4" fill="#0b6aa8" stroke="none"/>' for v in vie)
    return f'<g fill="none" stroke="#0b6aa8" stroke-width=".9">{s}<g transform="matrix(-1 0 0 1 {S} 0)">{s}</g></g>'

def svg(n, colore):
    t = open(f'{Q}/icone/{n}.svg', encoding='utf-8').read(); return re.sub(r'<title>.*?</title>', '', t).replace('<svg ', f'<svg fill="{colore}" ')
png = lambda n: f'<img src="icone/{n}.png" alt="">'
linea = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round">{d}</svg>'
BUSTA = '<svg viewBox="0 0 24 24"><path fill="#fff" d="M2 5h20v14H2z"/><path d="M2 5.6 12 14 22 5.6" fill="none" stroke="#044364" stroke-width="1.8"/></svg>'
CASA = linea('<path d="M3 11.5 12 4l9 7.5M5.5 9.6V20h13V9.6M9.5 20v-6h5v6"/>')

def sezione(p, r, titolo, corpo, lato):
    y = RIGHE[p][r]; a = f'style="top:{y}pt"'; b = f'style="top:{y+BARRA+STACCO}pt"'
    return f'<h2 class="{lato}" {a}>{titolo}</h2><div class="{lato} corpo" {b}>{corpo}</div>'
def voce(t, anno='', sotto='', punti=(), testo=''):
    return (f'<article><h3>{t}</h3>' + (f'<span class="anno">{anno}</span>' if anno else '') + (f'<p class="dove">{sotto}</p>' if sotto else '')
            + (f'<ul>{"".join(f"<li>{x}</li>" for x in punti)}</ul>' if punti else '') + (f'<p>{testo}</p>' if testo else '') + '</article>')
def pagina(n, corpo):
    return f'''<section class="pagina"><div class="scala"><svg class="fondo" viewBox="0 0 {W} {H}"><rect width="{S}" height="{H}" fill="#044364"/>{circuito()}{esagoni()}</svg>
<div class="foto"><i></i></div><header><{'h1' if n==1 else 'p class="h1"'}>Tiziano Mazzetti</{'h1' if n==1 else 'p'}><p class="ruolo">AI Consultant</p><hr></header>{corpo}
<footer>Autorizzo il trattamento dei dati personali contenuti in questo CV ai sensi del D.Lgs. 196/2003 e del Regolamento UE 2016/679 (GDPR).</footer></div></section>'''

riga = lambda i, t: f'<div class="riga"><span class="ico">{i}</span><span>{t}</span></div>'
contatti = riga(BUSTA, '<a href="mailto:tizianomazzetti@gmail.com">tizianomazzetti@gmail.com</a>') + riga(png('web'), f'<a href="{SITO}">tizianomazzetti.github.io</a>') + riga(svg('github', '#fff'), '<a href="https://github.com/TizianoMazzetti">github.com/TizianoMazzetti</a>')
studio = lambda t, d, a: f'<div class="studio"><h3>{t}</h3><p>{d}</p><p>{a}</p></div>'
formazione = studio('Attestato di tecnico di rete', 'ENGIM San Paolo, Roma', '02/2025 – 07/2025') + studio('Attestato di alfabetizzazione digitale', 'Fondazione Mondo Digitale', '11/2024 – 12/2024') + studio('Diploma alberghiero, ristorazione', 'I.P.S. «Maffeo Pantaleoni»', '2018 – 2021')
skills = '<ul class="skills">' + ''.join(f'<li>{x}</li>' for x in ['AI generativa e agenti AI', 'Avatar AI', 'Automazione e scripting', 'Sviluppo web', 'Realtà virtuale e visori', 'Modellazione 3D', 'Stampa 3D', 'Formazione Web3', 'Traduzione di videogiochi', 'Comunicazione in pubblico', 'Lavoro di squadra']) + '</ul>'
p1 = (sezione(1, 0, 'Informazioni e contatti', contatti, 'sx') + sezione(1, 1, 'Formazione', formazione, 'sx') + sezione(1, 2, 'Skills', skills, 'sx')
  + sezione(1, 0, 'Presentazione', '<p>Realizzo avatar AI, ambienti in realtà virtuale e applicazioni web. Ho girato l’Italia per insegnare ad aziende e clienti a usare i visori, e ho parlato in pubblico a eventi di informatica. Nel 2026 ho sviluppato Vexar, un CRM per agenti immobiliari, e pubblicato in italiano undici tra giochi e mod.</p>', 'dx')
  + sezione(1, 1, 'Esperienza lavorativa', '<div class="linea">' + voce('Tecnico informatico', '2025', 'Tech &amp; Toner', ['Assistenza su PC fissi, portatili e telefoni.', 'Vendita, contatto con il cliente e magazzino.'])
     + voce('Modellatore 3D e ambienti virtuali', '2024', 'Fondazione Olitec', ['Stanze virtuali da visitare con il visore.', 'Avatar che parlano e rispondono grazie all’AI.', 'Ricerca sull’uso dell’AI nel lavoro e in azienda.'])
     + voce('Aiuto cuoco', '2018 – 2022', '', ['Lavoro di squadra e rispetto dei tempi.']) + '</div>', 'dx')
  + sezione(1, 2, 'Lavori', '<div class="linea">' + voce('Klaus', testo='Avatar AI in un totem, dentro un negozio di informatica di Roma. Risponde ai clienti.')
     + voce('Miss Italia', testo='Showroom virtuale sulla storia del concorso, visitato da decine di persone insieme.')
     + voce('Gundam a Lucca Comics', testo='Hangar in realtà virtuale con i robot a grandezza naturale.') + '</div>', 'dx'))
due = lambda i, a, b: riga(i, f'<b>{a}</b><br>{b}')
progetti = '<div class="progetti">' + due(CASA, 'Vexar', 'CRM per agenti immobiliari') + due(png('traduzioni'), 'Traduzioni italiane', 'Undici tra giochi e mod') + due(svg('unity', '#fff'), 'Fallout in Unity', 'Il primo Fallout in 3D') + due(png('arbiter'), 'Arbiter', 'Notizie e post per LinkedIn') + due(png('web'), 'Sito personale', 'HTML, CSS e JavaScript') + '</div>'
def griglia(t, voci): return f'<h3 class="gruppo">{t}</h3><div class="griglia">' + ''.join(f'<div><span class="ico">{i}</span><small>{n}</small></div>' for n, i in voci) + '</div>'
digitali = (griglia('AI generative', [(n, png(n.lower())) for n in ('Perplexity', 'Grok', 'Gemini', 'Claude', 'Manus')])
  + griglia('Design e sviluppo', [('VS Code', svg('visualstudiocode', '#2aa7f0')), ('Unity', svg('unity', '#fff')), ('Blender', png('blender')), ('Canva', png('canva')), ('Antigravity', png('antigravity'))])
  + griglia('Web3', [('Spatial', png('spatial')), ('Meta Quest', png('metaquest')), ('Brave', png('brave'))])
  + griglia('Reti professionali', [('LinkedIn', svg('linkedin', '#fff')), ('GitHub', svg('github', '#fff'))]))
qr = re.search(r'<path.*?/>', open(f'{Q}/qr.svg', encoding='utf-8').read(), re.S).group(0)
telefono = f'<svg class="tel" viewBox="0 0 72 122"><rect width="72" height="122" rx="7"/><rect x="28" y="9" width="16" height="2" rx="1" fill="#fff"/><rect x="4" y="21" width="64" height="64" fill="#fff"/><g transform="translate(7 24) scale({58/29})">{qr}</g><text x="36" y="106" text-anchor="middle" fill="#fff" font-size="7.5" letter-spacing=".4">IL MIO SITO</text></svg>'
p2 = (sezione(2, 0, 'Progetti personali', progetti, 'sx') + sezione(2, 1, 'Digital skills', digitali, 'sx')
  + sezione(2, 0, 'Sito e lavori', f'<div class="sito"><div><p>Ho realizzato ambienti virtuali per riunioni aziendali, showroom da visitare con il visore, avatar AI per l’assistenza ai clienti e chatbot su misura. Ho preparato anche materiali di formazione su visori e Web3.</p><p class="forte">Tutti i progetti sono sul mio sito:<br><a href="{SITO}">tizianomazzetti.github.io</a></p></div>{telefono}</div>', 'dx')
  + sezione(2, 1, 'Descrizione dei progetti', '<div class="linea larga">' + voce('Vexar', '2026', 'Fondatore e sviluppatore', testo='CRM per agenti immobiliari italiani: immobili, trattative, agenda, annunci scritti con l’AI, stime e visure catastali. In sviluppo. Next.js, Supabase, Stripe e Claude API.')
     + voce('Traduzioni italiane di videogiochi', '2026', 'Pubblicate gratis su Nexus Mods come XSpettro101X', testo='Quattro The Elder Scrolls: Arena, Daggerfall Unity, Battlespire e Redguard. Fallout: London, circa 100.000 righe, e Fallout: New California, altre 33.000. Più altre cinque mod.')
     + voce('Fallout in Unity', '2026', 'Trailer su YouTube', testo='Il primo Fallout ricostruito in 3D, in prima persona e con combattimento in tempo reale. In sviluppo, sarà gratuito.')
     + voce('Arbiter', '2025', 'Web app', testo='Filtra le notizie e prepara i post per LinkedIn. Python e Streamlit, con Gemini e DuckDuckGo.') + '</div>', 'dx'))
css = f'''@font-face{{font-family:R;src:url(roboto-400.woff2)}}@font-face{{font-family:R;font-weight:700;src:url(roboto-700.woff2)}}@font-face{{font-family:R;font-style:italic;src:url(roboto-400i.woff2)}}
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}html{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font:10pt/16pt R;color:#464a4e;width:210mm}}a{{color:inherit;text-decoration:none}}ul{{list-style:none}}
.pagina{{position:relative;width:210mm;height:296.9mm;overflow:hidden;contain:strict;break-after:page}}.pagina:last-child{{break-after:auto}}
.scala{{position:absolute;left:0;top:0;width:{W}pt;height:{H}pt;transform:scale({1/K});transform-origin:0 0}}
.fondo{{position:absolute;left:0;top:0;width:{W}pt;height:{H}pt}}
.foto{{position:absolute;left:{S/2-50}pt;top:24pt;width:100pt;height:100pt;background:#fff;padding:6pt}}
.foto i{{display:block;width:88pt;height:88pt;background:#d2cdbe url(foto.png) no-repeat;background-size:{324*88/242:.3f}pt auto;background-position:{-82*88/242:.3f}pt {-108*88/242:.3f}pt}}
header{{position:absolute;left:272pt;top:24pt;height:100pt;display:flex;flex-direction:column;justify-content:center}}
h1,.h1{{font:700 28.8pt/34pt R;color:#2b2b2b;margin-left:-.6pt}}.ruolo{{font-size:12pt;line-height:20pt;color:#2b2b2b}}hr{{width:88pt;border:0;height:.75pt;background:#2b2b2b;margin-top:8pt}}
h2{{position:absolute;height:{BARRA}pt;font:700 14pt/{BARRA}pt R;letter-spacing:.7pt;text-transform:uppercase;white-space:nowrap}}
h2.sx{{left:24pt;width:{S-24}pt;padding-left:12pt;background:#20668a;color:#fff}}h2.dx{{left:272pt;color:#2b2b2b}}
.corpo{{position:absolute}}.corpo.sx{{left:36pt;width:200pt;color:#fff}}.corpo.dx{{left:272pt;width:299pt}}
h3{{font:700 10pt/16pt R;letter-spacing:.8pt;text-transform:uppercase;color:#2b2b2b}}.sx h3{{color:#fff;font-size:9pt;line-height:13pt;letter-spacing:.7pt}}
.ico{{display:flex;align-items:center;justify-content:center;width:18pt;height:18pt;flex:none}}.ico>*{{display:block;max-width:100%;max-height:100%;width:18pt;height:18pt;object-fit:contain}}
.riga{{display:grid;grid-template-columns:18pt 1fr;column-gap:12pt;align-items:center}}.riga+.riga{{margin-top:12pt}}
.progetti .riga{{line-height:14pt}}.progetti .riga+.riga{{margin-top:10pt}}
.studio+.studio{{margin-top:22pt}}
.skills li,article li{{position:relative;padding-left:12pt}}.skills li::before,article li::before{{content:"";position:absolute;left:0;top:6.5pt;width:3pt;height:3pt;border-radius:50%;background:currentColor}}
.linea{{position:relative}}.linea::before{{content:"";position:absolute;left:2.625pt;top:8pt;bottom:0;width:.75pt;background:#464a4e}}
article{{position:relative;padding-left:18pt}}article+article{{margin-top:14pt}}.larga article+article{{margin-top:18pt}}
article::before{{content:"";position:absolute;left:0;top:5pt;width:6pt;height:6pt;border-radius:50%;background:#464a4e}}
.anno{{position:absolute;right:0;top:0;height:16pt;min-width:38pt;padding:0 8pt;border-radius:8pt;background:#7db9d3;color:#2b2b2b;font-size:9pt;line-height:16pt;text-align:center}}
.dove{{font-weight:700}}
.sito{{display:grid;grid-template-columns:1fr 72pt;column-gap:24pt;align-items:center}}.forte{{font-weight:700;color:#2b2b2b;margin-top:8pt}}.forte a{{color:#3f78d0;text-decoration:underline;text-underline-offset:2pt}}.tel{{width:72pt;height:122pt;display:block;font-family:R}}.tel path{{stroke:#000}}
.griglia{{display:grid;grid-template-columns:repeat(5,39.5pt);margin:8pt 0 20pt -10.75pt}}.griglia div{{display:flex;flex-direction:column;align-items:center}}small{{font-size:5.4pt;line-height:8pt;margin-top:4pt;letter-spacing:.35pt;text-transform:uppercase;white-space:nowrap}}
footer{{position:absolute;left:272pt;width:299pt;bottom:24pt;font-size:7.5pt;line-height:11pt;font-style:italic}}'''
ingrandisci = lambda t: re.sub(r'(-?\d*\.?\d+)pt\b', lambda m: f'{float(m[1])*K:.5g}pt' if abs(float(m[1])*K) < 1000 else f'{float(m[1])*K:.3f}pt', t)
css, p1, p2 = map(ingrandisci, (css, p1, p2))
html = f'<!doctype html><html lang="it"><head><meta charset="utf-8"><title>Tiziano Mazzetti, curriculum</title><style>{css}</style></head><body>{pagina(1,p1)}{pagina(2,p2)}</body></html>'
open(f'{Q}/cv.html', 'w', encoding='utf-8', newline='\n').write(html)
fuori = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(Q), 'Mazzetti_Tiziano_CV_2026.pdf')
chrome = next(p for p in (r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe') if os.path.exists(p))
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    subprocess.run([chrome, '--headless=new', '--disable-gpu', '--allow-file-access-from-files', f'--user-data-dir={t}', '--no-pdf-header-footer', f'--print-to-pdf={fuori}', 'file:///' + Q.replace('\\', '/') + '/cv.html'], check=True, timeout=60, capture_output=True)
print(fuori, os.path.getsize(fuori))
