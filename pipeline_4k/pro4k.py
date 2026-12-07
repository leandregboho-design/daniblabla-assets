# Moteur "analyse pro" Dani blabla : photos/clips reels + cartes de donnees
import json, math, os, sys, glob, subprocess, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
S = int(os.environ.get('PRO_S', '2')); RW, RH = W * S, H * S
D = os.environ.get('PRO_DIR', '/home/claude/w45/')
FD = os.environ.get('PRO_FONTS', '/usr/share/fonts/opentype/inter/')
_f = {}
class SFont:
    def __init__(self, name, size): self.f = ImageFont.truetype(FD + name + '.otf', max(1, int(round(size * S)))); self.size = size
    def getlength(self, t): return self.f.getlength(t) / S
def F(name, size):
    k = (name, size)
    if k not in _f: _f[k] = SFont(name, size)
    return _f[k]
def _p(xy): return [(a * S, b * S) for a, b in xy] if isinstance(xy[0], (tuple, list)) else [v * S for v in xy]
class Dr:
    def __init__(self, im): self.d = ImageDraw.Draw(im)
    def text(self, xy, txt, font=None, fill=None, stroke_width=0, stroke_fill=None):
        self.d.text((xy[0] * S, xy[1] * S), txt, font=font.f, fill=fill, stroke_width=int(stroke_width * S), stroke_fill=stroke_fill)
    def rounded_rectangle(self, box, r, fill=None, outline=None, width=0):
        self.d.rounded_rectangle(_p(box), r * S, fill=fill, outline=outline, width=int(width * S))
    def rectangle(self, box, fill=None, outline=None, width=0): self.d.rectangle(_p(box), fill=fill, outline=outline, width=int(width * S))
    def ellipse(self, box, fill=None, outline=None, width=0): self.d.ellipse(_p(box), fill=fill, outline=outline, width=int(width * S))
    def line(self, pts, fill=None, width=0, joint=None): self.d.line(_p(pts), fill=fill, width=int(width * S), joint=joint)
    def polygon(self, pts, fill=None): self.d.polygon(_p(pts), fill=fill)
ORANGE = (255, 138, 0); GREEN = (18, 183, 106); RED = (235, 72, 77); WHITE = (255, 255, 255)
INK = (10, 14, 24); GREY = (205, 210, 220)
ACC = {'o': ORANGE, 'g': GREEN, 'r': RED, 'w': WHITE}
X0 = 80; WMAX = 840

def eo(u): u = max(0, min(1, u)); return 1 - (1 - u) ** 3
def eio(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)

def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()

# ---------- fonds ----------
_frames = {}
def bg(folder, t, dur=None):
    if folder not in _frames: _frames[folder] = sorted(glob.glob(D + folder + '/*.jpg'))
    fs = _frames[folder]
    if dur and len(fs) < dur * FPS: t = t * len(fs) / (dur * FPS)
    k = min(int(t * FPS), len(fs) - 1)
    im = Image.open(fs[k]).convert('RGB')
    return im if im.size == (RW, RH) else im.resize((RW, RH), Image.LANCZOS)

def make_overlay():
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(H):
        # sombre en haut (titres) et en bas, plus clair au milieu bas pour voir l'image
        a = 0.42
        if y < 260: a = 0.42 + 0.38 * (1 - y / 260) ** 1.6
        elif y < 1250: a = 0.42 + 0.18 * math.sin(math.pi * (y - 260) / 990)
        else: a = 0.36 + 0.40 * ((y - 1250) / 670) ** 1.5
        d.line([(0, y), (W, y)], fill=(6, 9, 18, int(255 * min(a, 0.9))))
    vg = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(vg)
    vd.ellipse([-260, -160, W + 260, H + 160], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 150)); dark.putalpha(Image.eval(vg, lambda v: int((255 - v) * 0.6)))
    ov.alpha_composite(dark)
    return ov.resize((RW, RH), Image.BICUBIC)
OVERLAY = None

# ---------- primitives ----------
def rr(d, box, r, fill=None, outline=None, width=0): d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)

def layer(): return Image.new('RGBA', (RW, RH), (0, 0, 0, 0))

def paste_a(cv, im, alpha):
    if alpha <= 0: return
    bb = im.getchannel('A').getbbox()
    if not bb: return
    c = im.crop(bb)
    if alpha < 1:
        a = c.getchannel('A').point(lambda v: int(v * alpha)); c.putalpha(a)
    cv.alpha_composite(c, (bb[0], bb[1]))

def shadow_text(d, xy, txt, font, fill, sh=4):
    d.text((xy[0] + sh, xy[1] + sh), txt, font=font, fill=(0, 0, 0, 140))
    d.text(xy, txt, font=font, fill=fill)

def wrap_words(words, font, maxw):
    lines, cur = [], []
    for w in words:
        test = ' '.join(x[0] for x in cur + [w])
        if cur and font.getlength(test) > maxw: lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    return lines

def parse_acc(text):
    out = []; acc = False
    for tok in text.split(' '):
        a = acc or tok.startswith('[')
        if tok.startswith('['): acc = True
        clean = tok.replace('[', '').replace(']', '')
        out.append((clean, acc or a))
        if tok.endswith(']'): acc = False
    return out

# ---------- elements ----------
def el_kicker(cv, e, tl, dur):
    col = ACC.get(e.get('c', 'o')); f = F('Inter-ExtraBold', 34)
    txt = e['text'].upper(); tw = f.getlength(txt)
    u = eo((tl) / 0.35); x = X0 - 60 * (1 - u)
    L = layer(); d = Dr(L)
    rr(d, [x, e['y'], x + tw + 44, e['y'] + 62], 14, fill=col + (255,))
    d.text((x + 22, e['y'] + 10), txt, font=f, fill=INK if col != RED else WHITE)
    paste_a(cv, L, u)

def el_head(cv, e, tl, dur):
    size = e.get('size', 88); f = F(e.get('font', 'InterDisplay-Black'), size)
    words = parse_acc(e['text']); lines = wrap_words(words, f, e.get('w', WMAX))
    lh = int(size * 1.12); y = e['y']; i = 0
    for ln in lines:
        x = X0
        for (w, a) in ln:
            u = eo((tl - i * 0.07) / 0.32)
            if u > 0:
                L = layer(); d = Dr(L)
                col = ACC[e.get('c', 'o')] if a else tuple(e.get('fg') or WHITE)
                shadow_text(d, (x, y + 34 * (1 - u)), w, f, col + (255,), sh=3)
                paste_a(cv, L, u)
            x += f.getlength(w + ' '); i += 1
        y += lh

def fmt_num(v, e):
    dec = e.get('dec', 0)
    s = f"{v:,.{dec}f}".replace(',', ' ').replace('.', ',')
    return e.get('pre', '') + s + e.get('suf', '')

def el_stat(cv, e, tl, dur):
    col = ACC.get(e.get('c', 'o')); y = e['y']; h = e.get('h', 230)
    u = eo(tl / 0.4)
    L = layer(); d = Dr(L)
    x = X0 + 40 * (1 - u)
    rr(d, [x, y, x + WMAX, y + h], 30, fill=(12, 16, 28, 205), outline=(255, 255, 255, 40), width=2)
    rr(d, [x, y, x + 12, y + h], 6, fill=col + (255,))
    cu = eio((tl - 0.15) / e.get('cd', 1.2))
    v = e['a'] + (e['b'] - e['a']) * cu
    d.text((x + 50, y + 22), fmt_num(v, e), font=F('InterDisplay-Black', e.get('size', 112)), fill=WHITE)
    d.text((x + 54, y + h - 66), e['label'], font=F('Inter-SemiBold', 36), fill=GREY + (255,))
    paste_a(cv, L, u)

def el_text(cv, e, tl, dur):
    u = eo(tl / 0.35); f = F(e.get('font', 'Inter-SemiBold'), e.get('size', 44))
    L = layer(); d = Dr(L)
    y = e['y'] + 20 * (1 - u)
    lines_ = []
    for para in e['text'].split('\n'):
        cur = ''
        for w in para.split(' '):
            tst = (cur + ' ' + w).strip()
            if cur and f.getlength(tst) > WMAX - 20: lines_.append(cur); cur = w
            else: cur = tst
        lines_.append(cur)
    for k, line in enumerate(lines_):
        shadow_text(d, (X0, y + k * int(e.get('size', 44) * 1.25)), line, f, tuple(e.get('fg') or GREY) + (255,), sh=2)
    paste_a(cv, L, u)

def el_source(cv, e, tl, dur):
    e = dict(e, y=e.get('y', 1500) if e.get('keep') else 205)
    u = eo(tl / 0.4); f = F('Inter-Medium', 25)
    L = layer(); d = Dr(L)
    txt = e['text']; tw = f.getlength(txt)
    rr(d, [X0, e.get('y', 1500), X0 + tw + 36, e.get('y', 1500) + 50], 12, fill=(0, 0, 0, 150))
    d.text((X0 + 18, e.get('y', 1500) + 10), txt, font=f, fill=(235, 238, 245, 255))
    paste_a(cv, L, u * 0.95)

def el_row(cv, e, tl, dur):
    ok = e.get('ok', True); col = GREEN if ok else RED; y = e['y']
    u = eo(tl / 0.35); x = X0 + 70 * (1 - u)
    L = layer(); d = Dr(L)
    rr(d, [x, y, x + WMAX, y + 108], 26, fill=(12, 16, 28, 210), outline=col + (120,), width=3)
    cx, cy = x + 58, y + 54
    d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=col + (255,))
    if ok: d.line([(cx - 15, cy + 1), (cx - 4, cy + 13), (cx + 17, cy - 12)], fill=WHITE, width=8, joint='curve')
    else:
        d.line([(cx - 12, cy - 12), (cx + 12, cy + 12)], fill=WHITE, width=8); d.line([(cx - 12, cy + 12), (cx + 12, cy - 12)], fill=WHITE, width=8)
    d.text((x + 112, y + 27), e['text'], font=F('Inter-ExtraBold', 46), fill=WHITE)
    paste_a(cv, L, u)

def el_pills(cv, e, tl, dur):
    L = layer(); d = Dr(L); x = X0; f = F('Inter-Black', 46)
    for k, (txt, c, t0) in enumerate(e['items']):
        u = eo((tl - t0) / 0.3)
        tw = f.getlength(txt)
        if u > 0:
            s = 0.7 + 0.3 * u
            P = Image.new('RGBA', (int((tw + 70) * S), 100 * S), (0, 0, 0, 0)); pd = Dr(P)
            rr(pd, [0, 0, tw + 69, 99], 50, fill=ACC[c] + (255,))
            pd.text((35, 20), txt, font=f, fill=INK if c in ('o', 'w') else WHITE)
            P = P.resize((max(1, int(P.width * s)), max(1, int(P.height * s))))
            tmp = layer(); tmp.alpha_composite(P, (int((x + (tw + 70) * (1 - s) / 2) * S), int((e['y'] + 50 * (1 - s)) * S)))
            paste_a(cv, tmp, u)
        x += tw + 70 + 24

def el_chart(cv, e, tl, dur):
    y0 = e['y']; h = 520; x0 = X0; w = WMAX
    u = eo(tl / 0.4)
    L = layer(); d = Dr(L)
    rr(d, [x0, y0, x0 + w, y0 + h], 30, fill=(12, 16, 28, 215), outline=(255, 255, 255, 40), width=2)
    d.text((x0 + 36, y0 + 26), 'Population (millions)', font=F('Inter-SemiBold', 30), fill=GREY + (255,))
    px0, px1, py0, py1 = x0 + 70, x0 + w - 70, y0 + h - 80, y0 + 110
    vmax = 130
    X = lambda yr: px0 + (yr - 2026) / (2100 - 2026) * (px1 - px0)
    Y = lambda v: py0 - v / vmax * (py0 - py1)
    for g in (0, 50, 100):
        d.line([(px0, Y(g)), (px1, Y(g))], fill=(255, 255, 255, 35), width=2)
        d.text((x0 + 18, Y(g) - 16), str(g), font=F('Inter-Medium', 24), fill=(180, 186, 200, 255))
    for yr in (2026, 2050, 2100):
        d.text((X(yr) - 34, py0 + 18), str(yr), font=F('Inter-Bold', 28), fill=GREY + (255,))
    pts = [(2026, 33.5, 0.2), (2050, 56, e['t50']), (2100, 104, e['t100'])]
    # ligne cible 120
    if tl > e['t120']:
        a = eo((tl - e['t120']) / 0.4)
        for xx in range(int(px0), int(px1), 28):
            d.line([(xx, Y(120)), (min(xx + 16, px1), Y(120))], fill=RED + (int(255 * a),), width=5)
        d.text((px0 + 10, Y(120) - 46), '120 M ? pas avant 2100', font=F('Inter-ExtraBold', 30), fill=RED + (int(255 * a),))
    prev = None
    for (yr, v, t0) in pts:
        if tl < t0: break
        k = eio((tl - t0) / 0.8)
        if prev:
            xa, ya = prev; xb, yb = X(yr), Y(v)
            d.line([(xa, ya), (xa + (xb - xa) * k, ya + (yb - ya) * k)], fill=ORANGE + (255,), width=9)
        if k > 0.95 or prev is None:
            cx, cy = X(yr), Y(v)
            d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=ORANGE + (255,), outline=WHITE, width=4)
            lab = f"{str(v).replace('.', ',').rstrip('0').rstrip(',')} M"
            f = F('InterDisplay-Black', 46); lw = f.getlength(lab)
            lx = min(cx - lw / 2, px1 - lw + 20)
            d.text((lx, cy - 72), lab, font=f, fill=WHITE)
        prev = (X(yr), Y(v))
    paste_a(cv, L, u)

# carte Cote d'Ivoire (Natural Earth via world-atlas)
_civ = None
def civ_poly():
    global _civ
    if _civ: return _civ
    t = json.load(open('/home/claude/libre/assets/node_modules/world-atlas/countries-50m.json'))
    sx, sy = t['transform']['scale']; tx, ty = t['transform']['translate']
    arcs = []
    for a in t['arcs']:
        x = y = 0; p = []
        for dx, dy in a: x += dx; y += dy; p.append((x * sx + tx, y * sy + ty))
        arcs.append(p)
    g = [g for g in t['objects']['countries']['geometries'] if str(g.get('id')) == '384'][0]
    def ring(ix):
        p = []
        for i in ix:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]; p.extend(a if not p else a[1:])
        return p
    rings = [ring(r) for r in g['arcs']] if g['type'] == 'Polygon' else [ring(r) for pp in g['arcs'] for r in pp]
    _civ = rings; return rings

def el_map(cv, e, tl, dur):
    rings = civ_poly(); y0 = e['y']; size = e.get('s', 460); cx0 = e.get('x', 600)
    lon0, lon1, lat0, lat1 = -8.7, -2.4, 4.3, 10.8
    P = lambda lo, la: (cx0 - size / 2 + (lo - lon0) / (lon1 - lon0) * size, y0 + size - (la - lat0) / (lat1 - lat0) * size)
    u = eo(tl / 0.6)
    L = layer(); d = Dr(L)
    for r in rings:
        pts = [P(lo, la) for lo, la in r]
        d.polygon(pts, fill=ORANGE + (int(150 * u),))
        d.line(pts + [pts[0]], fill=WHITE + (int(230 * u),), width=4)
    ax, ay = P(-4.01, 5.36)
    if tl > e.get('tp', 0.5):
        k = ((tl - e.get('tp', 0.5)) % 1.2) / 1.2
        rad = 14 + 60 * k
        d.ellipse([ax - rad, ay - rad, ax + rad, ay + rad], outline=WHITE + (int(255 * (1 - k)),), width=5)
        d.ellipse([ax - 14, ay - 14, ax + 14, ay + 14], fill=WHITE, outline=INK, width=3)
        lab = e.get('label', 'Abidjan'); f = F('Inter-ExtraBold', 34)
        rr(d, [ax - 20, ay + 26, ax - 20 + f.getlength(lab) + 36, ay + 82], 14, fill=(12, 16, 28, 230))
        d.text((ax - 2, ay + 34), lab, font=f, fill=WHITE)
    paste_a(cv, L, u)

def el_timeline(cv, e, tl, dur):
    y = e['y']; u = eo(tl / 0.35)
    L = layer(); d = Dr(L)
    rr(d, [X0, y, X0 + WMAX, y + 240], 30, fill=(12, 16, 28, 215), outline=(255, 255, 255, 40), width=2)
    xa, xb = X0 + 80, X0 + WMAX - 80; yy = y + 150
    d.line([(xa, yy), (xb, yy)], fill=(255, 255, 255, 60), width=10)
    k = eio((tl - 0.2) / 1.6)
    d.line([(xa, yy), (xa + (xb - xa) * k, yy)], fill=ORANGE + (255,), width=10)
    for i, yr in enumerate(range(2026, 2037)):
        xx = xa + (xb - xa) * i / 10
        if (i / 10) <= k + 1e-6:
            r = 10 if i in (0, 10) else 6
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=WHITE)
    f = F('InterDisplay-Black', 58)
    d.text((xa - 30, y + 36), '2026', font=f, fill=WHITE)
    if k > 0.98: d.text((xb - f.getlength('2036') + 30, y + 36), '2036', font=f, fill=ORANGE)
    paste_a(cv, L, u)

def el_versus(cv, e, tl, dur):
    y = e['y']; L = layer(); d = Dr(L); wcard = (WMAX - 30) / 2
    for k, (txt, c, t0) in enumerate(e['items']):
        u = eo((tl - t0) / 0.35)
        if u <= 0: continue
        x = X0 + k * (wcard + 30); yy = y + 50 * (1 - u)
        C = layer(); cd = Dr(C)
        rr(cd, [x, yy, x + wcard, yy + 200], 34, fill=ACC[c] + (255,))
        f = F('InterDisplay-Black', 56); tw = f.getlength(txt)
        cd.text((x + (wcard - tw) / 2, yy + 62), txt, font=f, fill=INK if c in ('w', 'o') else WHITE)
        paste_a(cv, C, u)
    if tl > e['items'][1][2] - 0.1:
        f = F('InterDisplay-Black', 44); u = eo((tl - e['items'][1][2]) / 0.3)
        T = layer(); td = Dr(T)
        cx = X0 + WMAX / 2; td.ellipse([cx - 44, y + 56, cx + 44, y + 144], fill=INK + (255,), outline=WHITE, width=4)
        mid = e.get('mid', 'OU'); td.text((cx - f.getlength(mid) / 2, y + 74), mid, font=f, fill=WHITE)
        paste_a(cv, T, u)

def el_cta(cv, e, tl, dur):
    u = eo(tl / 0.35); s = 1 + 0.04 * math.sin(tl * 6)
    f = F('Inter-Black', 50); txt = e['text']; tw = f.getlength(txt)
    P = Image.new('RGBA', (int((tw + 110) * S), 120 * S), (0, 0, 0, 0)); pd = Dr(P)
    rr(pd, [0, 0, tw + 109, 119], 60, fill=ORANGE + (255,)); pd.text((55, 28), txt, font=f, fill=INK)
    P = P.resize((int(P.width * s), int(P.height * s)))
    L = layer(); L.alpha_composite(P, (int(e.get('x', X0) * S), int((e['y'] + 30 * (1 - u)) * S)))
    paste_a(cv, L, u)


# ---------- sous-titres ----------
import numpy as np, soundfile as sf, re
NUMS = [("trente-trois millions et demi", "33,5 millions"), ("cinquante-six millions", "56 millions"), ("cent quatre millions", "104 millions"),
        ("cent vingt millions", "120 millions"), ("deux mille cinquante", "2050"), ("deux mille cent", "2100"), ("dix-huit ans et demi", "18,5 ans"),
        ("deux mille vingt-six", "2026"), ("deux mille trente-six", "2036"), ("six millions", "6 millions"), ("quatre enfants", "4 enfants"),
        ("deux fois", "2 fois"), ("Cent vingt millions", "120 millions")]
EXTRA_KEYS = set(os.environ.get('PRO_KEYS', '').split(','))
KEYW = {'millions', '120', '33,5', '56', '104', '2050', '2100', '18,5', '2026', '2036', '6', '4', '2', 'rêve.', 'cauchemar.', 'jeunesse.', 'danger', 'chance', 'démographique.', 'France', 'Abidjan,', 'mégapole', 'peur.', 'école,', 'emploi', 'santé', 'maintenant.', 'prévision.', 'commentaire,', 'Dani', 'blabla', 'enfants.'}
def voiced(path):
    x, sr = sf.read(path)
    if x.ndim > 1: x = x.mean(1)
    hop = int(sr * 0.02); e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x) - hop, hop)])
    th = max(0.01, e.max() * 0.06); on = e > th
    segs = []; st = None
    for i, v in enumerate(on):
        if v and st is None: st = i
        if not v and st is not None:
            if i - st >= 3: segs.append([st * 0.02, i * 0.02])
            st = None
    if st is not None: segs.append([st * 0.02, len(on) * 0.02])
    if not segs: segs = [[0.15, max(0.5, len(x) / sr - 0.35)]]  # piste muette (Short sans voix) : sous-titres repartis sur la scene
    merged = []
    for s_ in segs:
        if merged and s_[0] - merged[-1][1] < 0.12: merged[-1][1] = s_[1]
        else: merged.append(s_)
    return merged
def captions(text, wavp):
    for a, b in NUMS: text = text.replace(a, b)
    words = text.replace('…', '… ').split()
    segs = voiced(wavp); tot = sum(b - a for a, b in segs)
    w8 = [len(w) + 2 for w in words]; W8 = sum(w8)
    def m(v):
        for a, b in segs:
            if v <= b - a: return a + v
            v -= b - a
        return segs[-1][1]
    acc = 0; times = []
    for w in w8: times.append((m(acc / W8 * tot), m((acc + w) / W8 * tot))); acc += w
    chunks = []; cur = []
    for i, w in enumerate(words):
        cur.append(i)
        if len(cur) >= 3 or re.search(r'[.,?!…]$', w):
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    out = []
    for c in chunks: out.append(([words[i] for i in c], [times[i] for i in c]))
    return out

def draw_caps(cv, caps, tl):
    for k, (ws, ts) in enumerate(caps):
        st = ts[0][0] - 0.05; en = caps[k + 1][1][0][0] - 0.05 if k + 1 < len(caps) else ts[-1][1] + 0.4
        if not (st <= tl < en): continue
        u = eo((tl - st) / 0.12)
        disp = [w.upper() for w in ws]; fs = 62
        while True:
            f = F('Inter-Black', fs); widths = [f.getlength(w) for w in disp]; sp = f.getlength(' ')
            total = sum(widths) + sp * (len(disp) - 1)
            if total <= W - 120 or fs <= 40: break
            fs -= 2
        x = (W - total) / 2; y = 1395 + 18 * (1 - u)
        L = layer(); d = Dr(L)
        for i, w in enumerate(disp):
            active = ts[i][0] <= tl
            key = ws[i] in KEYW or ws[i].strip('.,?!…') in KEYW or bool(re.search(r'\d', ws[i])) or ws[i].strip('.,?!…') in EXTRA_KEYS
            col = ORANGE if (active and key) else (WHITE if active else (200, 200, 205))
            if active and key:
                rr(d, [x - 10, y - 2, x + widths[i] + 10, y + fs * 1.22], 14, fill=(0, 0, 0, 150))
            d.text((x, y), w, font=f, fill=col + (255,), stroke_width=5, stroke_fill=(0, 0, 0, 230))
            x += widths[i] + sp
        paste_a(cv, L, u)
        break

# ---------- etalonnage, grain, transitions ----------
from PIL import ImageEnhance
GRAIN = None
def grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.10); im = ImageEnhance.Color(im).enhance(1.12)
    return im
def grain(cv, fr):
    global GRAIN
    if GRAIN is None:
        rng = np.random.default_rng(7); GRAIN = []
        for _ in range(6):
            n = rng.normal(128, 34, (RH // 2, RW // 2)).clip(0, 255).astype('uint8')
            g = Image.fromarray(n).resize((RW, RH)).convert('RGBA'); g.putalpha(12); GRAIN.append(g)
    cv.alpha_composite(GRAIN[fr % 6])
def whip(im, k):
    if k <= 0: return im
    z = 1 + 0.10 * k; w2, h2 = int(RW * z), int(RH * z)
    im = im.resize((w2, h2)).crop(((w2 - RW) // 2, (h2 - RH) // 2, (w2 - RW) // 2 + RW, (h2 - RH) // 2 + RH))
    return im.filter(ImageFilter.BoxBlur(int((2 + 22 * k) * S)))

def el_crit(cv, e, tl, dur):
    y = e['y']; u = eo(tl / 0.3); x = X0 + 60 * (1 - u)
    L = layer(); d = Dr(L); col = ACC.get(e.get('c', 'o'))
    rr(d, [x, y, x + WMAX, y + 92], 22, fill=(12, 16, 28, 215), outline=(255, 255, 255, 35), width=2)
    rr(d, [x, y, x + 10, y + 92], 5, fill=col + (255,))
    v = e['v']; fs, vs = 42, 50
    while fs > 26 and F('Inter-Bold', fs).getlength(e['text']) + F('InterDisplay-Black', vs).getlength(v) + 72 + 34 > WMAX:
        fs -= 1; vs = max(28, vs - 1)
    fl = F('Inter-Bold', fs); f = F('InterDisplay-Black', vs); tw = f.getlength(v)
    d.text((x + 36, y + 46 - fs * 0.58), e['text'], font=fl, fill=WHITE)
    d.text((x + WMAX - 36 - tw, y + 46 - vs * 0.6), v, font=f, fill=col)
    paste_a(cv, L, u)

def el_score(cv, e, tl, dur):
    y = e['y']; L = layer(); d = Dr(L)
    for k, (name, val, win, t0) in enumerate(e['items']):
        u = eo((tl - t0) / 0.35)
        if u <= 0: continue
        yy = y + k * 230; col = GREEN if win else (150, 156, 170)
        rr(d, [X0, yy, X0 + WMAX, yy + 200], 28, fill=(12, 16, 28, int(225 * u)), outline=(col + (200,)) if win else (255, 255, 255, 40), width=4 if win else 2)
        d.text((X0 + 36, yy + 22), name, font=F('Inter-ExtraBold', 44), fill=WHITE + (int(255 * u),))
        k2 = eio((tl - t0 - 0.2) / 1.2); v = val * k2
        bx0, bx1, by = X0 + 36, X0 + WMAX - 230, yy + 120
        rr(d, [bx0, by, bx1, by + 38], 19, fill=(255, 255, 255, 40))
        if k2 > 0.02: rr(d, [bx0, by, bx0 + (bx1 - bx0) * v / 100, by + 38], 19, fill=col + (255,))
        s_ = f"{v:.2f}".rstrip('0').rstrip('.').replace('.', ',')
        f = F('InterDisplay-Black', 64); d.text((X0 + WMAX - 36 - f.getlength(s_), yy + 96), s_, font=f, fill=WHITE + (int(255 * u),))
    cv.alpha_composite(L)

def el_vs(cv, e, tl, dur):
    y = e['y']; L = layer(); d = Dr(L)
    a, b = e['a'], e['b']
    u1 = eo(tl / 0.35); u2 = eo((tl - e.get('tb', 0.6)) / 0.35); uv = eo((tl - e.get('tb', 0.6) + 0.2) / 0.3)
    f = F('InterDisplay-Black', e.get('size', 70))
    if u1 > 0:
        C = layer(); cd = Dr(C); x = X0 - 80 * (1 - u1)
        rr(cd, [x, y, x + WMAX, y + 150], 30, fill=ORANGE + (255,)); cd.text((x + 40, y + 34), a, font=f, fill=INK); paste_a(L, C, u1)
    if uv > 0:
        C = layer(); cd = Dr(C); cx = X0 + WMAX / 2; cy = y + 205
        cd.ellipse([cx - 56, cy - 56, cx + 56, cy + 56], fill=WHITE, outline=INK, width=6)
        fv = F('InterDisplay-Black', 52); cd.text((cx - fv.getlength('VS') / 2, cy - 34), 'VS', font=fv, fill=INK); paste_a(L, C, uv)
    if u2 > 0:
        C = layer(); cd = Dr(C); x = X0 + 80 * (1 - u2)
        rr(cd, [x, y + 260, x + WMAX, y + 410], 30, fill=(255, 255, 255, 245)); cd.text((x + 40, y + 294), b, font=f, fill=INK); paste_a(L, C, u2)
    cv.alpha_composite(L)

FACE_CACHE = {}
def face_img(path, d):
    k = (path, d)
    if k not in FACE_CACHE:
        D2 = d * S; im = Image.open(path).convert('RGBA').resize((D2, D2), Image.LANCZOS)
        m = Image.new('L', (D2 * 4, D2 * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, D2 * 4 - 1, D2 * 4 - 1], fill=255)
        im.putalpha(m.resize((D2, D2), Image.LANCZOS)); FACE_CACHE[k] = im
    return FACE_CACHE[k]

def el_face(cv, e, tl, dur):
    items = e['items']; n = len(items); d = e.get('d', 250); y = e['y']
    gap = (WMAX - n * d) / (n + 1)
    L = layer(); dr = Dr(L)
    for i, it in enumerate(items):
        path, label, t0 = it[0], it[1], it[2]; col = ACC.get(it[3] if len(it) > 3 else 'o')
        u = eo((tl - t0) / 0.35)
        if u <= 0: continue
        dd = max(8, int(d * (0.6 + 0.4 * u)))
        cx = X0 + gap * (i + 1) + d * i + d / 2; cy = y + d / 2
        dr.ellipse([cx - dd / 2 - 7, cy - dd / 2 - 7, cx + dd / 2 + 7, cy + dd / 2 + 7], fill=col + (int(255 * u),))
        L.alpha_composite(face_img(path, dd), (int((cx - dd / 2) * S), int((cy - dd / 2) * S)))
        if label:
            fs = 36
            while fs > 22 and F('Inter-ExtraBold', fs).getlength(label) > d + gap - 24: fs -= 1
            f = F('Inter-ExtraBold', fs); tw = f.getlength(label)
            dr.text((cx - tw / 2, y + d + 22), label, font=f, fill=WHITE + (int(255 * u),))
    if e.get('credit', True) and any(tl >= it[2] for it in items):
        f = F('Inter-Bold', 22); c = 'Photos Wikimedia Commons'; tw = f.getlength(c)
        dr.text((X0 + WMAX - tw, y + d + (78 if any(it[1] for it in items) else 24)), c, font=f, fill=(255, 255, 255, 150))
    cv.alpha_composite(L)

EL = dict(kicker=el_kicker, head=el_head, stat=el_stat, text=el_text, source=el_source, row=el_row,
          pills=el_pills, crit=el_crit, score=el_score, vs=el_vs, chart=el_chart, map=el_map, timeline=el_timeline, versus=el_versus, cta=el_cta, face=el_face)

def brand(cv, t, total):
    L = layer(); d = Dr(L)
    d.rectangle([0, 0, W, 10], fill=(255, 255, 255, 50))
    d.rectangle([0, 0, int(W * t / total), 10], fill=ORANGE + (255,))
    d.ellipse([X0, 150, X0 + 22, 172], fill=ORANGE + (255,))
    d.text((X0 + 34, 143), 'DANI BLABLA', font=F('Inter-Black', 34), fill=WHITE)
    d.text((X0 + 34 + F('Inter-Black', 34).getlength('DANI BLABLA  '), 145), os.environ.get('PRO_TAG', '·  ET SI… ?'), font=F('Inter-SemiBold', 32), fill=(255, 200, 140, 255))
    cv.alpha_composite(L)

def render(spec, out):
    global OVERLAY
    OVERLAY = make_overlay()
    scenes = spec['scenes']
    for i, sc in enumerate(scenes):
        sc['voice'] = D + f't{i + 1}.wav'; sc['D'] = wav_len(sc['voice']) + sc.get('extra', 0.5)
    total = sum(s['D'] for s in scenes)
    starts = []; acc = 0
    for s in scenes: starts.append(acc); acc += s['D']
    lines = json.load(open(D + 'script_lines.json'))
    for i, sc in enumerate(scenes):
        if i < len(lines): sc['caps'] = captions(lines[i], sc['voice'])
    nfr = int(total * FPS)
    fr0 = int(os.environ.get('PRO_FR0', 0)); fr1 = min(nfr, int(os.environ.get('PRO_FR1', nfr)))
    vout = os.environ.get('PRO_VOUT', D + 'pro_video.mp4')
    if os.environ.get('PRO_SKIPRENDER'): return starts, total
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{RW}x{RH}', '-r', str(FPS),
                          '-i', '-'] + (['-c:v', 'libx265', '-preset', os.environ.get('PRO_X265', 'fast'), '-crf', os.environ.get('PRO_FCRF', '21'), '-x265-params', 'vbv-maxrate=12000:vbv-bufsize=24000:log-level=error', '-tag:v', 'hvc1'] if os.environ.get('PRO_PARTS265') else ['-c:v', 'libx264', '-preset', os.environ.get('PRO_PRESET', 'veryfast'), '-crf', os.environ.get('PRO_CRF', '15')]) + ['-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', vout], stdin=subprocess.PIPE)
    si = 0
    for fr in range(fr0, fr1):
        t = fr / FPS
        while si < len(scenes) - 1 and t >= starts[si + 1]: si += 1
        sc = scenes[si]; tl = t - starts[si]; dur = sc['D']
        im = grade(bg(sc['bg'], tl, dur))
        dprev = tl; dnext = dur - tl
        k = 0
        if si > 0 and dprev < 0.16: k = 1 - dprev / 0.16
        if si < len(scenes) - 1 and dnext < 0.16: k = max(k, 1 - dnext / 0.16)
        cv = whip(im, k).convert('RGBA')
        cv.alpha_composite(OVERLAY)
        if sc.get('dim'): cv.alpha_composite(Image.new('RGBA', (RW, RH), (0, 0, 0, int(255 * sc['dim']))))
        ui = layer()
        for e in sc['els']:
            if tl >= e.get('t', 0): EL[e['k']](ui, e, tl - e.get('t', 0), dur)
        fade = 1 - eo((tl - (dur - 0.22)) / 0.22) if tl > dur - 0.22 and si < len(scenes) - 1 else 1
        paste_a(cv, ui, fade)
        if sc.get('caps'): draw_caps(cv, sc['caps'], tl)
        grain(cv, fr)
        brand(cv, t, total)
        p.stdin.write(cv.convert('RGB').tobytes())
    p.stdin.close(); p.wait()
    return starts, total

def lufs(paths):
    import tempfile
    lst = tempfile.mktemp(suffix='.txt'); open(lst, 'w').write(''.join(f"file '{x}'\n" for x in paths))
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'concat', '-safe', '0', '-i', lst, '-af', 'aformat=sample_rates=44100:channel_layouts=stereo,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    os.remove(lst)
    import re
    return float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', r)[-1])

def mix(spec, starts, total, out):
    sfx = os.environ.get('PRO_SFX', '/home/claude/ext/sfx-kit/sounds/')
    ins = []; flt = []; n = 0
    def add(path, at, vol):
        nonlocal n
        if not os.path.exists(path): return
        ins.extend(['-i', path]); flt.append(f'[{n}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={vol},adelay={int(max(0, at) * 1000)}|{int(max(0, at) * 1000)}[a{n}]'); n += 1
    voices = []
    for i, sc in enumerate(spec['scenes']):
        add(sc['voice'], starts[i] + 0.05, 1.0); voices.append(n - 1)
        if i > 0: add(sfx + 'whooshes/whoosh-fast-medium.wav', starts[i] - 0.1, 0.42)
        if sc.get('riser'): add(sfx + 'risers-and-fallers/riser-2s-soft.wav', starts[i] - 1.9, 0.3)
        for e in sc['els']:
            at = starts[i] + e.get('t', 0)
            if e['k'] == 'stat':
                add(sfx + 'data/data-countup-medium.wav', at + 0.1, 0.28); add(sfx + 'data/data-number-land.wav', at + 1.3, 0.35)
            if e['k'] == 'chart': add(sfx + 'data/data-chart-reveal.wav', at, 0.3)
            if e['k'] == 'head' and e.get('hit'): add(sfx + 'cinematic-hits/cinematic-drum-big.wav', at, 0.30)
            if e['k'] == 'map': add(sfx + 'whooshes/whoosh-slow-medium.wav', at - 0.4, 0.3)
            if e['k'] in ('row', 'crit'): add(sfx + 'interface/click-button-soft.wav', at, 0.35)
            if e['k'] == 'score':
                for it in e['items']: add(sfx + 'data/data-countup-medium.wav', at + it[3] + 0.2, 0.28); add(sfx + 'data/data-number-land.wav', at + it[3] + 1.4, 0.35); add(sfx + 'cinematic-hits/cinematic-drum-big.wav', at + it[3] + 1.4, 0.26)
            if e['k'] == 'vs': add(sfx + 'cinematic-hits/cinematic-slam-big.wav', at + e.get('tb', 0.6) - 0.2, 0.3)
            if e['k'] in ('kicker',) and i == 0: add(sfx + 'cinematic-hits/cinematic-slam-big.wav', at, 0.35)
            if e['k'] == 'pills':
                for it in e['items']: add(sfx + 'pops/pop-large-in.wav', at + it[2], 0.3)
            if e['k'] == 'versus':
                for it in e['items']: add(sfx + 'pops/pop-large-in.wav', at + it[2], 0.32)
            if e['k'] == 'face':
                for it in e['items']: add(sfx + 'pops/pop-large-in.wav', at + it[2], 0.28)
            if e['k'] == 'timeline': add(sfx + 'data/data-progress-long.wav', at + 0.2, 0.25)
    vmix = ''.join(f'[a{v}]' for v in voices)
    others = ''.join(f'[a{k}]' for k in range(n) if k not in voices)
    music = n; ins.extend(['-stream_loop', '-1', '-i', spec['music']])
    vg = -16 - lufs([sc['voice'] for sc in spec['scenes']]); mg = float(os.environ.get('PRO_MLUFS', '-36')) - lufs([spec['music']])  # PRO_MLUFS=-17 pour un Short sans voix
    g = ';'.join(flt)
    g += f';{vmix}amix=inputs={len(voices)}:normalize=0,volume={vg:.2f}dB,apad=whole_dur={total:.2f}[vo];[vo]asplit=2[vo1][vo2]'
    g += f';[{music}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={mg:.2f}dB,atrim=0:{total:.2f},afade=t=out:st={total - 1.5:.2f}:d=1.5[mu]'
    g += ';[mu][vo2]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=400[mud]'
    g += f';[vo1][mud]{others}amix=inputs={2 + len([k for k in range(n) if k not in voices])}:normalize=0,alimiter=limit=0.72:level=false,apad[out]'
    cmd = ['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-i', D + 'pro_video.mp4', '-filter_complex', g, '-map', f'{n + 1}:v', '-map', '[out]',
           ] + (['-c:v', 'copy'] if os.environ.get('PRO_PARTS265') else ['-c:v', 'libx265', '-preset', os.environ.get('PRO_X265', 'fast'), '-crf', os.environ.get('PRO_FCRF', '21'), '-x265-params', 'vbv-maxrate=12000:vbv-bufsize=24000:log-level=error',
           '-tag:v', 'hvc1', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']) + ['-movflags', '+faststart',
           '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', f'{total:.2f}', '-shortest', out]
    subprocess.run(cmd, check=True)

def planche(out, starts, total, jpg):
    ims = []
    for s in [x + 0.6 for x in starts] + [x - 0.4 for x in starts[1:]] + [total - 0.3]:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{s:.2f}', '-i', out, '-frames:v', '1', '-vf', 'scale=270:-2', '/tmp/pl.jpg'])
        ims.append(Image.open('/tmp/pl.jpg').copy())
    ims = ims[:len(starts)] + ims[len(starts):]
    cols = 8; rows = math.ceil(len(ims) / cols)
    P = Image.new('RGB', (270 * cols, 480 * rows))
    for k, im in enumerate(ims): P.paste(im, ((k % cols) * 270, (k // cols) * 480))
    P.save(jpg)

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    starts, total = render(spec, out)
    if os.environ.get('PRO_FR1') and not os.environ.get('PRO_SKIPRENDER'):
        print('partie', os.environ.get('PRO_VOUT')); sys.exit(0)
    mix(spec, starts, total, out)
    planche(out, starts, total, out.replace('.mp4', '_planche.jpg'))
    print('duree', round(total, 1))
