"""Misura il PDF: uv run --no-project --with pymupdf --with opencv-python-headless python controlla.py file.pdf cartella"""
import re,sys,pymupdf,collections,cv2,numpy as np
d=pymupdf.open(sys.argv[1]); ko=[]; T=.2
def ok(n,v,a,t=T):
    if abs(v-a)>t: ko.append(f'{n}: {v:.2f} invece di {a:.2f}')
assert len(d)==2
for n,p in enumerate(d,1):
    L=[]
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines',[]):
            c=[k for s in l['spans'] for k in s['chars'] if k['c'].strip()]
            if c: s=l['spans'][0]; L.append((c[0]['origin'][0],c[0]['origin'][1],c[-1]['bbox'][2],s['size'],''.join(k['c'] for q in l['spans'] for k in q['chars']).strip(),'Bold' in s['font']))
    # margini sinistri ammessi
    G=(36,48,66,272,290,302); col=collections.Counter()
    for x,y,x2,z,t,b in L:
        if z<6 or t in('IL MIO SITO',) or t[:3] in('201','202') and x>400: continue
        g=min(G,key=lambda v:abs(v-x)); col[g]+=1; ok(f'p{n} sinistra «{t[:24]}»',x,g,.2); 
        if x2>(237 if x<248 else 571.6): ko.append(f'p{n} esce a destra «{t[:30]}» {x2:.1f}')
    # intestazioni alla stessa altezza
    H=[(x,y,t) for x,y,x2,z,t,b in L if abs(z-14)<.2]; sx=sorted(y for x,y,t in H if x<248); dx=sorted(y for x,y,t in H if x>248)
    assert len(sx)==len(dx); [ok(f'p{n} intestazioni',a,b,.05) for a,b in zip(sx,dx)]
    # forme: pillole a filo destro, col numero al centro; punti in asse con la linea e col titolo
    D=p.get_drawings(); hexc=lambda g:'%02x%02x%02x'%tuple(round(c*255) for c in g['fill']) if g.get('fill') else ''
    pil=[g['rect'] for g in D if hexc(g)=='7db9d3']; pt=[g['rect'] for g in D if hexc(g)=='464a4e' and 5<g['rect'].width<7]; ln=[g['rect'] for g in D if hexc(g)=='464a4e' and g['rect'].width<1.2 and g['rect'].height>40]
    for r in pil:
        ok(f'p{n} pillola a destra',r.x1,571); m=[q for q in L if r.x0<q[0]<r.x1 and r.y0<q[1]<r.y1][0]
        ok(f'p{n} numero {m[4]} centro x',(m[0]+m[2])/2,(r.x0+r.x1)/2); ok(f'p{n} numero {m[4]} centro y',m[1]-m[3]*.711/2,(r.y0+r.y1)/2)
    for r in pt:
        ok(f'p{n} punto su linea',(r.x0+r.x1)/2,(ln[0].x0+ln[0].x1)/2,.15); m=min((q for q in L if abs(q[0]-290)<1),key=lambda q:abs(q[1]-r.y1)); ok(f'p{n} punto col titolo {m[4][:16]}',m[1]-m[3]*.711/2,(r.y0+r.y1)/2)
    f=[g['rect'] for g in D if hexc(g)=='ffffff' and 98<g['rect'].width<102 and g['rect'].y0<40][0]; ok(f'p{n} foto in asse',(f.x0+f.x1)/2,124,.1)
    if n==2: # etichette centrate sotto le icone e colonna centrale in asse con la foto
        for x,y,x2,z,t,b in L:
            if z<6 and x<248: c=(x+x2)/2; g=min(range(5),key=lambda k:abs(45+39.5*k-c)); ok(f'etichetta {t}',c,45+39.5*g,.2)
    print(f'p{n}: righe {len(L)}, margini {dict(col)}, pillole {len(pil)}, punti {len(pt)}, link {[l.get("uri") for l in p.get_links()]}')
    # interlinea: distanze fra righe consecutive del corpo
    m=p.get_pixmap(dpi=140); m.save(f'{sys.argv[2]}/v{n}.png')
m=d[1].get_pixmap(dpi=200); a=np.frombuffer(m.samples,np.uint8).reshape(m.height,m.width,3)[:,:,::-1].copy(); print('QR:',cv2.QRCodeDetector().detectAndDecode(a)[0])
t=''.join(p.get_text() for p in d); print('dati personali:',re.findall(r'\b3\d{2}[ .]?\d{3}[ .]?\d{3,4}\b|\b[Vv]ia [A-Z]\w+|\b\d{2}/\d{2}/\d{4}\b',t)); print('DIFETTI',len(ko)); print('\n'.join(ko[:30]))
