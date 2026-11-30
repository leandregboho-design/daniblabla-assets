import json, re, subprocess, os, html, math
import numpy as np
_J = json.load(open('/home/claude/promesses/lines.json'))
L = [tuple(x) for x in _J['L']]; IMGN = {int(k):v for k,v in _J['IMG'].items()}
ORDER = list(range(1, len(L)+1))
VOX = {i+1:'M' for i in range(len(L))}
def line(i):
    return L[i-1]
FULLTXT = {}

FPS = 30
import sys
VERT = os.environ.get('VERT')=='1'
SUB = os.environ.get('SUB')
if SUB: ORDER = [int(x) for x in SUB.split(',')]
P = os.environ.get('OUT','/home/claude/hf/promesses')
ZW = 920 if VERT else 1200
def dur(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
def env(p):
    a = subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-f','f32le','-ac','1','-ar','48000','-'],capture_output=True).stdout
    x = np.frombuffer(a, np.float32); h = 48000//FPS
    n = len(x)//h; r = np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))
    r = r/ (np.percentile(r,92)+1e-6); r = np.clip(r,0,1)
    return ''.join(str(int(round(v*9))) for v in r)

LEAD, TAIL = 0.3, 0.68
EXTRA = {'chapter':1.0,'counter':0.7,'bars':0.9,'grid':0.8,'compare':0.8,'map':0.6,'mapE':1.2,'list':0.6,'verdict':1.1,'title':0.4}
scenes = []; t = 0.0
for idx in ORDER:
    s,k,txt,sp = line(idx)
    vp = f'/home/claude/promesses/v/v{idx:02d}.wav'; d = dur(vp)
    who = s if s in 'AY' else ('A' if VOX[idx]=='C' else 'Y')
    D = LEAD + d + TAIL + EXTRA.get(k,0)
    if idx == 1: D += 0.4
    scenes.append(dict(idx=idx, s=s, who=who, kind=k, text=FULLTXT.get(idx,txt), spec=sp, start=round(t,3), vs=round(t+LEAD,3), vd=round(d,3), dur=round(D,3), env=env(vp), wav=vp))
    t += D
TOTAL = round(t + 1.5, 2)
print('scenes', len(scenes), 'total', TOTAL)
json.dump([{k:v for k,v in sc.items() if k!='env'} for sc in scenes], open(P+'/timeline.json' if SUB else '/home/claude/promesses/timeline.json','w'), ensure_ascii=False, indent=0)

E = lambda x: html.escape(re.sub(r' ([\?\!])', '\u00a0\\1', str(x)))
def fit(texts, maxw, base, k=0.64):
    m = max(len(x) for x in texts)
    return int(min(base, maxw/(k*m)))

# ---------- characters (bust, viewBox 0 0 400 500)
def awa_svg():
    return '''<svg viewBox="0 0 400 500" width="400" height="500"><g class="bob">
<path d="M30 500 C30 385 105 338 200 338 C295 338 370 385 370 500 Z" fill="#f7b733"/>
<path d="M30 500 C30 420 70 380 120 360 L150 500 Z" fill="#ef8f1f"/><path d="M370 500 C370 420 330 380 280 360 L250 500 Z" fill="#ef8f1f"/>
<circle cx="140" cy="430" r="10" fill="#19a463"/><circle cx="260" cy="450" r="10" fill="#19a463"/><circle cx="200" cy="470" r="10" fill="#19a463"/>
<rect x="172" y="295" width="56" height="60" rx="20" fill="#6e4126"/>
<path d="M150 338 Q200 392 250 338" fill="#6e4126"/>
<g class="head">
<ellipse cx="200" cy="215" rx="92" ry="106" fill="#7a4a2a"/>
<ellipse cx="108" cy="225" rx="14" ry="22" fill="#6e4126"/><ellipse cx="292" cy="225" rx="14" ry="22" fill="#6e4126"/>
<circle cx="106" cy="258" r="9" fill="#ffd23f"/><circle cx="294" cy="258" r="9" fill="#ffd23f"/>
<path d="M100 175 C95 80 160 40 215 45 C300 50 330 110 305 175 C280 140 130 140 100 175 Z" fill="#ff6a1a"/>
<path d="M112 150 C150 120 260 118 296 150 L300 168 C260 140 145 140 104 168 Z" fill="#19a463"/>
<path d="M215 45 C260 10 330 30 318 85 C300 60 260 50 230 60 Z" fill="#ff6a1a"/>
<path d="M140 190 Q160 180 180 190" stroke="#2a160c" stroke-width="7" fill="none" stroke-linecap="round"/>
<path d="M220 190 Q240 180 260 190" stroke="#2a160c" stroke-width="7" fill="none" stroke-linecap="round"/>
<g class="eyes"><ellipse cx="160" cy="215" rx="15" ry="17" fill="#fff"/><ellipse cx="240" cy="215" rx="15" ry="17" fill="#fff"/>
<g class="pup"><circle cx="160" cy="217" r="8" fill="#1b0f08"/><circle cx="240" cy="217" r="8" fill="#1b0f08"/><circle cx="163" cy="213" r="2.5" fill="#fff"/><circle cx="243" cy="213" r="2.5" fill="#fff"/></g></g>
<path d="M195 225 Q190 250 200 254 Q210 250 205 225" fill="#6a3c22"/>
<ellipse cx="168" cy="258" rx="14" ry="8" fill="#e0707a" opacity="0.35"/><ellipse cx="232" cy="258" rx="14" ry="8" fill="#e0707a" opacity="0.35"/>
<ellipse class="mouth" cx="200" cy="278" rx="24" ry="4" fill="#4a1018" stroke="#9b2f3c" stroke-width="5"/>
</g>
<g class="arm"><path d="M300 520 L335 410" stroke="#7a4a2a" stroke-width="38" stroke-linecap="round"/><circle cx="338" cy="398" r="27" fill="#7a4a2a"/><path d="M285 520 L318 430" stroke="#f7b733" stroke-width="44" stroke-linecap="round"/></g>
</g></svg>'''
def yao_svg():
    return '''<svg viewBox="0 0 400 500" width="400" height="500"><g class="bob">
<path d="M25 500 C25 380 100 335 200 335 C300 335 375 380 375 500 Z" fill="#2f6fde"/>
<path d="M200 345 L170 410 L200 500 L230 410 Z" fill="#1d4fa8"/>
<path d="M150 338 L200 395 L250 338 L232 330 L200 365 L168 330 Z" fill="#fff"/>
<rect x="170" y="292" width="60" height="58" rx="20" fill="#5b3a24"/>
<g class="head">
<ellipse cx="200" cy="210" rx="96" ry="108" fill="#5f3c25"/>
<ellipse cx="104" cy="222" rx="15" ry="23" fill="#553420"/><ellipse cx="296" cy="222" rx="15" ry="23" fill="#553420"/>
<path d="M106 170 C100 100 140 92 200 92 C260 92 300 100 294 170 C280 130 250 122 200 122 C150 122 120 130 106 170 Z" fill="#141414"/>
<path d="M120 270 C140 330 260 330 280 270 C265 300 240 312 200 312 C160 312 135 300 120 270 Z" fill="#1f1f1f"/>
<path d="M140 182 L182 180" stroke="#141414" stroke-width="9" stroke-linecap="round"/><path d="M218 180 L260 182" stroke="#141414" stroke-width="9" stroke-linecap="round"/>
<g class="eyes"><ellipse cx="160" cy="212" rx="14" ry="15" fill="#fff"/><ellipse cx="240" cy="212" rx="14" ry="15" fill="#fff"/>
<g class="pup"><circle cx="160" cy="214" r="7.5" fill="#120a05"/><circle cx="240" cy="214" r="7.5" fill="#120a05"/><circle cx="163" cy="210" r="2.4" fill="#fff"/><circle cx="243" cy="210" r="2.4" fill="#fff"/></g></g>
<rect x="128" y="190" width="64" height="46" rx="14" fill="none" stroke="#111" stroke-width="6"/><rect x="208" y="190" width="64" height="46" rx="14" fill="none" stroke="#111" stroke-width="6"/><path d="M192 208 L208 208" stroke="#111" stroke-width="6"/>
<path d="M195 225 Q188 250 200 255 Q212 250 205 225" fill="#4c2f1c"/>
<ellipse class="mouth" cx="200" cy="280" rx="26" ry="4" fill="#3a0d12" stroke="#7a2a2a" stroke-width="5"/>
</g>
<g class="arm"><path d="M100 520 L65 410" stroke="#5f3c25" stroke-width="38" stroke-linecap="round"/><circle cx="62" cy="398" r="27" fill="#5f3c25"/><path d="M115 520 L82 430" stroke="#2f6fde" stroke-width="44" stroke-linecap="round"/></g>
</g></svg>'''

# ---------- map
WA = json.load(open('/home/claude/ep4/wa_paths.json'))
EU = json.load(open('/home/claude/enq1/eu_paths.json'))
NAMES = {'CIV':"CÔTE D'IVOIRE",'GHA':'GHANA','BFA':'BURKINA FASO','MLI':'MALI','GIN':'GUINÉE','LBR':'LIBERIA'}
def centroid(d):
    pts = [tuple(map(float,p.split(','))) for p in re.findall(r'-?\d+\.?\d*,-?\d+\.?\d*', d)]
    a = np.array(pts); return a[:,0].mean(), a[:,1].mean()
CEN = {k: centroid(v) for k,v in WA.items()}
CEN['MLI'] = (CEN['MLI'][0], max(40, CEN['MLI'][1]))

bgclips = {}
def scene_html(i, sc):
    k, sp, sid = sc['kind'], sc['spec'], f's{i}'
    h = []
    if k == 'title':
        lines = sp['lines']; fs = fit(lines, ZW, 124)
        tone = ' warn' if sp.get('tone')=='warn' else ''
        h.append(f'<div class="zone"><div class="kicker{tone}">{E(sp["kicker"])}</div><div class="bigs" style="font-size:{fs}px">' + ''.join(f'<span class="line"><span>{E(x)}</span></span>' for x in lines) + '</div>')
        if sp.get('sub'): h.append(f'<div class="sub">{E(sp["sub"])}</div>')
        h.append('</div>')
    elif k == 'chapter':
        fs = fit([sp['label']], ZW-50, 116)
        h.append(f'<div class="zone chap"><div class="kicker">{E(sp["kicker"])}</div><div class="cnum">{E(sp["cnum"])}</div><div class="clabel" style="font-size:{fs}px"><span class="line"><span>{E(sp["label"])}</span></span></div><div class="cbar"></div></div>')
    elif k == 'counter':
        v = sp['value']; fs = fit([v], ZW, 230, 0.62)
        h.append(f'<div class="zone"><div class="cval" style="font-size:{fs}px"><span class="cnt">{E(v)}</span></div><div class="clab">{E(sp["label"])}</div>')
        if sp.get('stamp'): h.append(f'<div class="stamp">{E(sp["stamp"])}</div>')
        h.append('</div>')
    elif k == 'list':
        h.append(f'<div class="zone"><div class="kicker">{E(sp["kicker"])}</div><div class="items">' + ''.join(f'<div class="item"><span class="num">{n+1}</span><span class="it">{E(NB(x))}</span></div>' for n,x in enumerate(sp['items'])) + '</div></div>')
    elif k == 'compare':
        l, r = sp['left'], sp['right']
        h.append(f'<div class="zone"><div class="kicker">{E(sp["kicker"])}</div><div class="cmp"><div class="card g"><div class="cn">{E(l[0])}</div><div class="cv">{E(l[1])}</div></div><div class="vs">VS</div><div class="card n{' plain' if sp.get('plain') else ''}"><div class="cn">{E(r[0])}</div><div class="cv">{E(r[1])}</div>{"" if sp.get("plain") else '<div class="qm">?</div>'}</div></div></div>')
    elif k in ('bars',):
        rows = ''.join(f'<div class="brow{" hi" if a==sp.get("hi") else ""}{" neg" if sp.get("neg") else ""}"><div class="bl">{E(a)}</div><div class="bt"><div class="bf" data-w="{w}"></div></div><div class="bv">{E(v)}</div></div>' for a,w,v in sp['bars'])
        h.append(f'<div class="zone"><div class="kicker">{E(sp["stamp"])}</div><div class="bars">{rows}</div></div>')
    elif k == 'grid':
        rows = ''.join(f'<div class="grow"><div class="gl">{E(a)}</div><div class="gt"><div class="gf" data-w="{round(v/m*100,1)}"></div></div><div class="gv">{str(v).replace(".",",").replace(",0","")} / {m}</div></div>' for a,v,m in sp['rows'])
        h.append(f'<div class="zone"><div class="kicker">{E(sp["kicker"])}</div><div class="grid">{rows}</div><div class="gtot">TOTAL PROVISOIRE 52,5 / 100</div></div>')
    elif k == 'map':
        paths = ''.join(f'<path class="cty {"civ" if c=="CIV" else "nb"}" d="{d}"/>' for c,d in WA.items())
        cx, cy = CEN['CIV']
        links = ''.join(f'<path class="lk" d="M{cx:.0f},{cy:.0f} L{CEN[c][0]:.0f},{CEN[c][1]:.0f}"/>' for c in WA if c!='CIV')
        dots = ''.join(f'<circle class="dot" cx="{CEN[c][0]:.0f}" cy="{CEN[c][1]:.0f}" r="9"/>' for c in WA if c!='CIV')
        labels = ''.join(f'<text class="ml{" mc" if c=="CIV" else ""}" x="{CEN[c][0]:.0f}" y="{CEN[c][1]+(44 if c=="CIV" else -18):.0f}">{E(NAMES[c])}</text>' for c in WA)
        h.append(f'<div class="zone"><div class="kicker">{E(sp["kicker"])}</div><div class="msub">{E(sp["sub"])}</div><svg class="map" viewBox="-60 0 960 540">{paths}{links}{dots}<circle class="dot civd" cx="{cx:.0f}" cy="{cy:.0f}" r="14"/>{labels}</svg><div class="micons">{''.join(f'<span>{E(x)}</span>' for x in sp.get('icons',[]))}</div></div>')
    elif k == 'verdict':
        fs = fit([sp['word']], ZW, 210, 0.66)
        h.append(f'<div class="zone vz"><div class="kicker">{E(sp.get("kicker","VERDICT"))}</div><div class="vword {sp["tone"]}" style="font-size:{fs}px"><span>{E(sp["word"])}</span></div><div class="vsub">{E(sp["sub"])}</div></div>')
    elif k == 'mapE':
        vals = sp['vals']
        def col(c):
            if c not in vals: return 'eun'
            return 'eup' if vals[c].startswith('+') else 'eum'
        paths = ''.join(f'<path class="ecty {col(c)}{" efr" if c=="FRA" else ""}" d="{d}"/>' for c,d in EU['paths'].items())
        labs = ''.join(f'<g class="elab"><text x="{EU["lab"][c][0]:.0f}" y="{EU["lab"][c][1]:.0f}">{E(vals[c])}</text></g>' for c in vals)
        order = sorted(vals, key=lambda c: -float(vals[c].replace('−','-').replace(' %','').replace('+','')))
        NM = {'PRT':'PORTUGAL','ITA':'ITALIE','ESP':'ESPAGNE','FRA':'FRANCE','DEU':'ALLEMAGNE','GBR':'ROYAUME-UNI'}
        leg = ''.join(f'<div class="eleg {"p" if vals[c].startswith("+") else "m"}"><span class="en">{NM[c]}</span><span class="ev">{E(vals[c])}</span></div>' for c in order)
        h.append(f'<div class="zone"><div class="kicker">{E(sp["kicker"])}</div><div class="msub">{E(sp["sub"])}</div><div class="elegs">{leg}</div><svg class="emap" viewBox="0 0 {EU["W"]} {EU["H"]}">{paths}{labs}</svg></div>')
    elif k == 'dialog':
        side = 'l' if sc['s']=='A' else 'r'
        b = sp['bubble']; fs = (80 if len(b) <= 16 else 66) if VERT else (66 if len(b) <= 16 else 54)
        lab = 'LA QUESTION' if '?' in sc['text'] else ('LA RÉPONSE' if side=='r' else 'LA RÉACTION')
        h.append(f'<div class="bubble {side}" style="font-size:{fs+20}px"><div class="blab">{lab}</div><span>{E(NB(b))}</span></div>')
    return ''.join(h)

NB = lambda x: re.sub(r' ([\?\!])', '\u00a0\\1', x)
def chunks(text, maxc):
    parts = re.split(r'(?<=[\.\?\!,])\s+', text.strip()); out = []; cur = ''
    for p in parts:
        if not cur: cur = p
        elif len(cur) + 1 + len(p) <= maxc: cur += ' ' + p
        else: out.append(cur); cur = p
    if cur: out.append(cur)
    res = []
    for c in out:
        while len(c) > maxc:
            w = c.split(); a = ''
            while w and len(a) + len(w[0]) + 1 <= maxc*0.6: a = (a + ' ' + w.pop(0)).strip()
            res.append(a); c = ' '.join(w)
        res.append(c)
    m = []
    for c in res:
        if m and (len(c) < 26 or len(m[-1]) < 26) and len(m[-1]) + len(c) + 1 <= maxc: m[-1] += ' ' + c
        else: m.append(c)
    return m

# ---------- assemble
body = []; js = []; caps = []
BG = {'174030':(1,6),'133938':(2,6),'243656':(3,6),'41828':(5,6)}
SPEC_BG = {}
IMG = {1:975004,2:292994,3:424566,74:424566,4:424566,58:292994,5:7978588,6:3283466,7:1143485,59:1143485,8:6911566,9:6911566,10:6911566,
 11:3275901,60:3275901,61:3275901,12:3275901,13:975004,14:992552,15:5010803,16:9505450,62:3370970,17:4379656,18:3370970,
 19:1899854,20:2416718,63:2416718,21:1899854,22:1899854,23:1899854,24:7120297,25:1899854,26:2526241,27:5903274,28:2526241,
 29:1126197,64:2526241,65:424566,30:1126197,31:5219496,32:5219496,33:6911566,34:6911566,66:5219496,67:5219496,35:5219496,
 36:1255851,37:1255851,38:1255851,39:1255851,40:3370970,68:1255851,41:1255851,42:1899854,43:530055,44:4379656,69:4379656,
 45:3370970,46:3112508,70:424566,71:424566,47:3370970,48:2521144,49:2521144,72:2521144,73:2521144,50:1362586,51:1362586,
 52:2060093,53:143841,54:7978588,55:143841,56:530055,57:2526241}
# group consecutive scenes sharing an image
groups=[]
for i, sc in enumerate(scenes, 1):
    im = IMGN[sc['idx']]
    if groups and groups[-1][0]==im: groups[-1][2] = sc['start']+sc['dur']
    else: groups.append([im, sc['start'], sc['start']+sc['dur']])
BGI=[]
for n,(im,a,b) in enumerate(groups):
    body.append(f'<img id="bi{n}" class="clip bgimg" src="assets/img/{im}.jpg" data-start="{a:.3f}" data-duration="{b-a:.3f}"/>')
    BGI.append([n, round(a,3), round(b-a,3)])
PERS=[]
for sc in scenes:
    p=sc['spec'].get('person')
    if p and PERS and PERS[-1][0]==p and abs(PERS[-1][2]-sc['start'])<0.01: PERS[-1][2]=sc['start']+sc['dur']
    elif p: PERS.append([p,sc['start'],sc['start']+sc['dur']])
for n,(p,a,b2) in enumerate(PERS):
    body.append(f'<img id="pp{n}" class="clip person" src="assets/img/p_{p}.png" data-start="{a:.3f}" data-duration="{b2-a:.3f}"/>')
for i, sc in enumerate(scenes, 1):
    bg = SPEC_BG.get(sc['idx'])
    if bg:
        vd = min(6.0, sc['dur'])
        bgclips[bg] = BG[bg]
        body.append(f'<video id="bv{i}" class="clip bgvid" src="assets/bg_{bg}.mp4" muted data-start="{sc["start"]}" data-duration="{vd}"></video>')
        sc['bgvid'] = vd
layer_scene = []
for i, sc in enumerate(scenes, 1):
    lay = 'dlg' if sc['kind']=='dialog' else 'nar'
    layer_scene.append(f'<div id="s{i}" class="clip scene {sc["kind"]} {lay}" data-start="{sc["start"]}" data-duration="{sc["dur"]}">{scene_html(i, sc)}</div>')
    mc = 70 if VERT else 120
    ch = chunks(sc['text'], mc); tot = sum(len(c) for c in ch); a = sc['vs']
    for n,c in enumerate(ch):
        d = sc['vd'] * len(c)/tot; b = a + d
        end = b if n < len(ch)-1 else sc['start'] + sc['dur'] - 0.05
        caps.append(f'<div class="clip cap {lay}" data-start="{a:.3f}" data-duration="{end-a:.3f}"><span>{E(NB(c))}</span></div>')
        a = b
# chapter chip
chap_starts = [(sc['start'], sc['spec']['chip']) for sc in scenes if sc['kind']=='chapter']
chips = []
for n,(s,num) in enumerate(chap_starts):
    e = chap_starts[n+1][0] if n+1 < len(chap_starts) else TOTAL
    chips.append(f'<div class="clip chchip" data-start="{s}" data-duration="{e-s:.3f}">{E(num)}</div>')

CSS = open('/home/claude/promesses/style.css').read() + (open('/home/claude/promesses/vert.css').read() if VERT else '')
JS = open('/home/claude/promesses/anim.js').read()
data = dict(S=[sc['start'] for sc in scenes], D=[sc['dur'] for sc in scenes], VS=[sc['vs'] for sc in scenes], VD=[sc['vd'] for sc in scenes],
            W=[sc['who'] for sc in scenes], K=[sc['kind'] for sc in scenes], ENV=[sc['env'] for sc in scenes], TOTAL=TOTAL, VERT=VERT,
            LAY=['dlg' if sc['kind']=='dialog' else 'nar' for sc in scenes], BGI=BGI)
doc = f'''<!doctype html>
<html lang="fr" data-resolution="{'portrait' if VERT else 'landscape'}"><head><meta charset="UTF-8"/><meta name="viewport" content="{'width=1080, height=1920' if VERT else 'width=1920, height=1080'}"/>
<script src="assets/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{1080 if VERT else 1920}" data-height="{1920 if VERT else 1080}">
<div id="bgbase" class="clip" data-start="0" data-duration="{TOTAL}"><div id="glow"></div><div id="dots"></div></div>
{''.join(body)}
<div class="clip shade" data-start="0" data-duration="{TOTAL}"></div>
{''.join(layer_scene)}
<div id="chars" class="clip" data-start="0" data-duration="{TOTAL}"><div id="awa" class="char">{awa_svg()}</div><div id="yao" class="char">{yao_svg()}</div></div>
{''.join(caps)}
<div id="chip" class="clip" data-start="0" data-duration="{TOTAL}">DANI BLABLA</div>
<div id="ep" class="clip" data-start="0" data-duration="{TOTAL}">PROMESSES CONTRE RÉALITÉ · 2007-2026</div>
{''.join(chips)}
</div>
<script>const DATA={json.dumps(data)};
{JS}
</script></body></html>'''
os.makedirs(P+'/assets', exist_ok=True)
open(P+'/index.html','w').write(doc)
for bg,(ss,dd) in bgclips.items():
    out = f'{P}/assets/bg_{bg}.mp4'
    if not os.path.exists(out):
        subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(ss),'-t',str(dd),'-i',f'/home/claude/stock/{bg}.mp4','-an','-vf',(('scale=1080:1920' if bg in ('133938','24672') else 'scale=-2:1920,crop=1080:1920') if VERT else 'scale=1920:1080')+',fps=30','-c:v','libx264','-preset','veryfast','-crf','20','-g','15','-pix_fmt','yuv420p',out])
print('bg', bgclips, 'stock s', sum(sc.get('bgvid',0) for sc in scenes))
