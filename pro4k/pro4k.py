"""PRO4K - moteur video Dani blabla en 4K natif (2160x3840, 30 i/s).

Tout tourne gratuitement sur le processeur, sans credit.
  - photos reelles agrandies en 4K par Real-ESRGAN (modele photo realesr-general-x4v3)
  - relief 3D (camera qui avance dans la photo) avec MiDaS
  - etalonnage cinema, vignettage, grain argentique, transitions flash + zoom
  - typographie 4K animee (Inter Display, Anton), compteur anime sur les chiffres
  - sous-titres mot a mot (mot en cours en jaune)
  - controle automatique : aucun texte ne se chevauche ni ne sort de la zone sure
  - voix + musique avec ducking, -16 LUFS, crete -1.5 dB

Usage : python3 pro4k.py spec.json   (voir exemple_spec.json et LISEZMOI.md)
"""
import json, math, os, re, subprocess, sys, tempfile, hashlib
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import upscale4k, depth3d

W, H, FPS = 2160, 3840, 30
F = lambda n: os.path.join(HERE, 'fonts', n)
FONTS = {'black': F('InterDisplay-Black.otf'), 'xbold': F('InterDisplay-ExtraBold.otf'), 'bold': F('Inter-Bold.otf'),
         'semi': F('Inter-SemiBold.otf'), 'med': F('Inter-Medium.otf'), 'anton': F('Anton-Regular.ttf')}
YEL, CYAN, RED, GREEN, WHITE = (255, 212, 0), (63, 208, 255), (255, 77, 77), (46, 213, 115), (255, 255, 255)
ACCENT = {'yellow': YEL, 'cyan': CYAN, 'red': RED, 'green': GREEN, 'white': WHITE}
# zone sure Reels Facebook/TikTok : rien d'important hors de ce cadre
SAFE = (140, 560, 1880, 2620)        # x0, y0, x1, y1 du contenu
CAP_Y = 2860                          # ligne des sous-titres (zone 2700-3020)
GAP = 0.28                            # silence entre deux repliques


_CMAP = {}
def clean(txt, fk='bold'):
    """Retire les caracteres absents de la police (sinon carres vides a l'ecran)."""
    if fk not in _CMAP:
        from fontTools.ttLib import TTFont
        _CMAP[fk] = set(TTFont(FONTS[fk]).getBestCmap().keys())
    return ''.join(c for c in txt if ord(c) in _CMAP[fk] or c in ' ').strip()


def font(k, s):
    return ImageFont.truetype(FONTS[k], int(s))


def ease(t):
    t = min(1, max(0, t)); return 1 - (1 - t) ** 3


def sh(cmd):
    subprocess.run(cmd, check=True)


def dur_of(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True)
    return float(r.stdout.strip())


# ---------------------------------------------------------------- calques texte
class Layer:
    """Un element de texte deja dessine (RGBA) avec sa position et son animation."""
    def __init__(self, img, x, y, delay=0.0, kind='rise', name=''):
        self.img, self.x, self.y, self.delay, self.kind, self.name = img, int(x), int(y), delay, kind, name
        self.arr = np.asarray(img).astype(np.float32)

    @property
    def box(self):
        return (self.x, self.y, self.x + self.img.width, self.y + self.img.height)


def text_img(txt, fk, size, color=WHITE, stroke=0, stroke_col=(0, 0, 0), shadow=True, maxw=None, spacing=1.12, align='left'):
    f = font(fk, size); txt = clean(txt, fk)
    lines = wrap(txt, f, maxw) if maxw else [txt]
    asc, desc = f.getmetrics(); lh = int((asc + desc) * spacing)
    widths = [f.getlength(l) for l in lines]
    w = int(max(widths) + 2 * stroke + 40); h = int(lh * len(lines) + 2 * stroke + 40)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = 20 + stroke + ((w - 40 - 2 * stroke - widths[i]) / 2 if align == 'center' else 0)
        d.text((x, 20 + stroke + i * lh), l, font=f, fill=color + (255,), stroke_width=stroke, stroke_fill=stroke_col + (255,))
    if shadow:
        a = im.split()[3].filter(ImageFilter.GaussianBlur(size * 0.12))
        sh_ = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh_.putalpha(a.point(lambda v: v * 0.55))
        base = Image.new('RGBA', im.size, (0, 0, 0, 0)); base.alpha_composite(sh_, (0, int(size * 0.05))); base.alpha_composite(im)
        im = base
    return im


def wrap(txt, f, maxw):
    words, lines, cur = txt.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if f.getlength(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def pill(txt, fk, size, bg, fg=(0, 0, 0), padx=None, pady=None, outline=None, radius=None):
    f = font(fk, size); txt = clean(txt, fk); tw = f.getlength(txt); asc, desc = f.getmetrics()
    padx = padx or size * 0.55; pady = pady or size * 0.32
    w, h = int(tw + 2 * padx), int(asc + desc + 2 * pady)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius or h // 2, fill=bg, outline=outline, width=6 if outline else 0)
    d.text((padx, pady), txt, font=f, fill=fg + (255,) if len(fg) == 3 else fg)
    return im


def card(txt, size=104, icon=None, accent=CYAN, maxw=1740, fk='bold'):
    """Carte verre sombre avec un liseré de couleur a gauche."""
    txt = clean(txt, fk); icon = clean(icon or '', 'bold') or None
    f = font(fk, size); inner = maxw - 120 - (int(size * 1.3) if icon else 0)
    lines = wrap(txt, f, inner); asc, desc = f.getmetrics(); lh = int((asc + desc) * 1.1)
    h = lh * len(lines) + 120; w = maxw
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=44, fill=(10, 14, 26, 205), outline=(255, 255, 255, 38), width=3)
    d.rounded_rectangle((0, 0, 22, h - 1), radius=11, fill=accent + (255,))
    x = 70
    if icon:
        d.text((x, 60), icon, font=font('bold', size), fill=accent + (255,)); x += int(size * 1.3)
    for i, l in enumerate(lines):
        d.text((x, 60 + i * lh), l, font=f, fill=(255, 255, 255, 255))
    return im


# ---------------------------------------------------------------- mise en page d'une scene
def layout(sc, idx, total_scenes, title=''):
    """Construit les calques d'une scene et verifie qu'aucun ne se chevauche."""
    L = []
    acc = ACCENT.get(sc.get('accent', 'cyan'), CYAN)
    L.append(Layer(pill('DANI BLABLA', 'anton', 96, YEL + (255,)), 140, 330, 0, 'fade', 'pastille'))
    if title:
        t = text_img(title.upper(), 'semi', 60, (230, 235, 245), shadow=True)
        L.append(Layer(t, SAFE[2] - t.width + 20, 330 + (L[0].img.height - t.height) // 2, 0, 'fade', 'rubrique'))
    y = sc.get('top', 760); d = 0.10
    typ = sc.get('type', 'stat')
    if sc.get('kicker'):
        k = text_img('—  ' + sc['kicker'].upper(), 'anton', 118, acc, stroke=5, stroke_col=(8, 10, 18))
        L.append(Layer(k, SAFE[0] - 20, y, d, 'rise', 'kicker')); y += k.height + 10; d += 0.12
    if sc.get('big'):
        size = 470 if typ == 'stat' else 300
        while size > 120:
            b = text_img(sc['big'], 'black', size, WHITE, maxw=None if typ == 'stat' else 1760, align='left')
            if b.width <= 1840: break
            size -= 20
        lay = Layer(b, SAFE[0] - 20, y, d, 'pop', 'big'); lay.count = sc.get('count'); lay.size = size
        L.append(lay); y += b.height + 10; d += 0.15
    if sc.get('sub'):
        s = text_img(sc['sub'], 'bold', 112, (235, 238, 245), maxw=1840)
        L.append(Layer(s, SAFE[0] - 20, y, d, 'rise', 'sub')); y += s.height + 40; d += 0.12
    for i, c in enumerate(sc.get('cards', [])):
        if isinstance(c, str): c = {'text': c}
        cc = card(c['text'], c.get('size', 100), c.get('icon'), ACCENT.get(c.get('accent', sc.get('accent', 'cyan')), acc))
        L.append(Layer(cc, SAFE[0], y, d, 'slide', f'carte{i}')); y += cc.height + 36; d += 0.18
    if sc.get('verdict'):
        v = sc['verdict']; col = {'vrai': GREEN, 'faux': RED, 'flou': (255, 170, 0)}.get(v.get('kind', 'flou'), YEL)
        p = pill(v['text'].upper(), 'anton', 110, col + (40,), col, outline=col + (255,))
        L.append(Layer(p, SAFE[0], y + 10, d + 0.1, 'pop', 'verdict')); y += p.height + 50
    if sc.get('photo') and not os.path.exists(sc['photo']):  # pas de photo : monogramme elegant
        nm = sc.get('person', ''); ini = ''.join(w[0] for w in nm.split()[:2]).upper() or '?'
        D = 560; im = Image.new('RGBA', (D, D), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.ellipse((0, 0, D - 1, D - 1), fill=(14, 20, 36, 235), outline=acc + (255,), width=14)
        f2 = font('black', 230); tw = f2.getlength(ini); a2, d2 = f2.getmetrics()
        dd.text(((D - tw) / 2, (D - a2 - d2) / 2), ini, font=f2, fill=(255, 255, 255, 255))
        L.append(Layer(im, SAFE[2] - D + 20, sc.get('photo_y', y), 0.05, 'pop', 'photo'))
        if sc.get('photo_y') is None: y += D + 40
        sc = dict(sc); sc.pop('photo')
    if sc.get('photo'):  # portrait encadre (photo DR ou Commons), a droite
        ph = Image.open(sc['photo']).convert('RGB'); pw = sc.get('photo_w', 760)
        ph = ph.resize((pw, int(ph.height * pw / ph.width)), Image.LANCZOS)
        fr = Image.new('RGBA', (pw + 24, ph.height + 24), acc + (255,)); fr.paste(ph, (12, 12))
        m = Image.new('L', fr.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, fr.width - 1, fr.height - 1), 40, fill=255); fr.putalpha(m)
        L.append(Layer(fr, SAFE[2] - fr.width + 20, sc.get('photo_y', y), 0.05, 'pop', 'photo'))
        if sc.get('photo_y') is None: y += fr.height + 40
    if sc.get('source'):
        s = text_img('SOURCE  ' + sc['source'], 'med', 58, (200, 208, 222), shadow=True, maxw=1840)
        L.append(Layer(s, SAFE[0] - 20, SAFE[3] - s.height + 20, 0.4, 'fade', 'source'))
    if sc.get('credit'):
        c = text_img(sc['credit'], 'med', 44, (190, 196, 210), shadow=True)
        L.append(Layer(c, SAFE[0] - 20, 3060, 0.4, 'fade', 'credit'))
    return L


def check_layout(L, name):
    pb = []
    for a in L:
        x0, y0, x1, y1 = a.box
        if a.name not in ('pastille', 'rubrique', 'credit') and (x0 < SAFE[0] - 30 or x1 > SAFE[2] + 80 or y0 < SAFE[1] - 40 or y1 > SAFE[3] + 40):
            pb.append(f'{name}: {a.name} sort de la zone sure {a.box}')
        if x1 > W or y1 > H: pb.append(f'{name}: {a.name} sort de l image')
    for i, a in enumerate(L):
        for b in L[i + 1:]:
            if 'photo' in (a.name, b.name) and {'pastille', 'rubrique'} & {a.name, b.name}:
                pass
            ax0, ay0, ax1, ay1 = a.box; bx0, by0, bx1, by1 = b.box
            m = 18  # marges transparentes des calques
            if ax0 + m < bx1 - m and bx0 + m < ax1 - m and ay0 + m < by1 - m and by0 + m < ay1 - m:
                pb.append(f'{name}: {a.name} touche {b.name}')
    return pb


# ---------------------------------------------------------------- fond et etalonnage
def grade_maps():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    vig = 1 - 0.38 * np.clip(r - 0.55, 0, 1) ** 1.6
    yn = yy / H
    # assombrit le haut (pastille), la zone texte et le bas (sous-titres)
    dark = 1 - 0.50 * np.exp(-((yn - 0.42) / 0.26) ** 2) - 0.35 * np.clip((0.12 - yn) / 0.12, 0, 1) - 0.45 * np.clip((yn - 0.68) / 0.32, 0, 1)
    m = (vig * dark).astype(np.float32)
    return cv2.merge([m, m, m])


def lut(warm=0.0):
    x = np.arange(256) / 255.0
    s = x + 0.12 * np.sin((x - 0.5) * 2 * np.pi) * 0.5 * -1  # courbe en S douce
    s = np.clip(0.03 + 0.95 * (3 * s ** 2 - 2 * s ** 3) * 0.55 + 0.45 * s, 0, 1)
    b = np.clip(s + 0.035 * (1 - x) - 0.02 * x * warm, 0, 1)   # ombres legerement bleutees
    r = np.clip(s + 0.03 * x * (1 + warm) - 0.01 * (1 - x), 0, 1)  # hautes lumieres chaudes
    g = s
    return [(c * 255 + 0.5).astype(np.uint8) for c in (b, g, r)]


def grain_plates(n=6, amp=7):
    rng = np.random.default_rng(7); pl = []
    for _ in range(n):
        g = rng.normal(0, amp, (H // 2, W // 2)).astype(np.float32)
        g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 0.6), (W, H), interpolation=cv2.INTER_LINEAR)
        pl.append((np.clip(g, 0, 127).astype(np.uint8), np.clip(-g, 0, 127).astype(np.uint8)))
    return pl


def background_frames(sc, n, cache):
    """Genere n images 4K BGR uint8 pour le fond de la scene."""
    src = sc['bg']
    if src.lower().endswith(('.mp4', '.mov', '.webm')):
        ss = sc.get('from', 0); avail = dur_of(src) - ss; slow = max(1.0, (n / FPS) / max(avail, 0.1))
        vf = (f"setpts=PTS*{slow:.4f},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
              f"fps={FPS},unsharp=5:5:0.6")
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', src, '-vf', vf, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
        last = None
        for _ in range(n):
            b = p.stdout.read(W * H * 3)
            if len(b) < W * H * 3:
                yield last; continue
            last = np.frombuffer(b, np.uint8).reshape(H, W, 3); yield last
        p.wait(); return
    key = hashlib.md5(open(src, 'rb').read()).hexdigest()[:12]
    up = os.path.join(cache, f'{key}_4k.png')
    if not os.path.exists(up):
        upscale4k.upscale(src, up, W, H)
    yield from depth3d.frames(up, n, sc.get('motion', 'push'), W, H)


# ---------------------------------------------------------------- sous-titres
def caption_layers(text, dur):
    clean = re.sub(r'\[[^\]]*\]', '', text).strip()
    words = clean.split()
    if not words: return []
    wts = [max(2, len(w)) + 1.5 for w in words]; tot = sum(wts); t = 0.0; times = []
    for wt in wts:
        dd = dur * wt / tot; times.append((t, t + dd)); t += dd
    out = []
    f = font('black', 150)
    for k in range(0, len(words), 3):
        ch = list(range(k, min(k + 3, len(words))))
        txt = ' '.join(words[j] for j in ch).upper()
        while f.getlength(txt) > 1800 and len(ch) > 1:
            ch = ch[:-1]; txt = ' '.join(words[j] for j in ch).upper()
        for wi in ch:
            a, b = times[wi][0], times[wi][1]
            im = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            x = (W - f.getlength(txt)) / 2
            for j in ch:
                w = words[j].upper()
                d.text((x, 40), w, font=f, fill=(YEL if j == wi else WHITE) + (255,), stroke_width=12, stroke_fill=(0, 0, 0, 255))
                x += f.getlength(w + ' ')
            out.append((a, b, np.asarray(im).astype(np.float32)))
        # le reste des mots non affiches (si coupe) reste dans le groupe suivant
    return out


# ---------------------------------------------------------------- rendu d'une scene
def comp(frame, arr, x, y, alpha=1.0):
    h, w = arr.shape[:2]; x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0 or alpha <= 0.003: return
    a = arr[y0 - y:y1 - y, x0 - x:x1 - x]
    al = a[:, :, 3:4] * (alpha / 255.0)
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    rgb = a[:, :, 2::-1]  # RGBA -> BGR
    frame[y0:y1, x0:x1] = (roi * (1 - al) + rgb * al).astype(np.uint8)


def number_frame(lay, t):
    """Compteur anime : 9,8 % monte de 0 a 9,8 et finit exactement sur le texte d'origine."""
    k = ease(t / 0.9)
    if k >= 0.999: return lay.arr
    m = re.match(r'^(\D*?)(\d[\d\s]*(?:[.,]\d+)?)(.*)$', lay.count_txt)
    if not m: return lay.arr
    pre, num, post = m.groups()
    sep = ',' if ',' in num else ('.' if '.' in num else None)
    dec = len(num.split(sep)[1]) if sep else 0
    val = float(num.replace(' ', '').replace(',', '.')); v = val * k
    s = f'{v:.{dec}f}'.replace('.', sep or '.') if dec else f'{int(round(v)):,}'.replace(',', ' ')
    if not hasattr(lay, '_cache'): lay._cache = {}
    if s not in lay._cache:
        lay._cache[s] = np.asarray(text_img(pre + s + post, 'black', lay.size, WHITE)).astype(np.float32)
    return lay._cache[s]


def render_scene(args):
    i, sc, dur, title, nsc, tmp, cache = args
    out = os.path.join(tmp, f's{i:02d}.mp4')
    if os.path.exists(out): return out
    n = int(round(dur * FPS))
    L = layout(sc, i, nsc, title)
    for l in L:
        if getattr(l, 'count', None): l.count_txt = sc['big']
    caps = caption_layers(sc.get('say', ''), dur - GAP) if sc.get('captions', True) else []
    G = grade_maps(); lb, lg, lr = lut(sc.get('warm', 0.0)); grains = grain_plates()
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-maxrate', '20M', '-bufsize', '40M', '-pix_fmt', 'yuv420p',
                            '-profile:v', 'high', '-level', '5.1', out + '.part.mp4'], stdin=subprocess.PIPE)
    for f_i, bg in enumerate(background_frames(sc, n, cache)):
        t = f_i / FPS
        fr = bg.copy()
        # etalonnage
        b, g, r = cv2.split(fr); fr = cv2.merge([cv2.LUT(b, lb), cv2.LUT(g, lg), cv2.LUT(r, lr)])
        fr = (fr.astype(np.float32) * G).astype(np.uint8)
        # transition d'entree : zoom 1.07 -> 1 et flash
        if f_i < 9 and i > 0:
            e = ease(f_i / 9); z = 1.07 - 0.07 * e
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
            fr = cv2.addWeighted(fr, 1.0, np.full_like(fr, 255), 0.30 * (1 - e), 0)
        # barre de progression
        p = (i + t / dur) / nsc
        cv2.rectangle(fr, (0, 0), (W, 14), (40, 40, 40), -1); cv2.rectangle(fr, (0, 0), (int(W * p), 14), YEL[::-1], -1)
        # calques
        for l in L:
            lt = t - l.delay; e = ease(lt / 0.45)
            if lt < 0: continue
            arr = number_frame(l, lt) if getattr(l, 'count', None) else l.arr
            dx = dy = 0
            if l.kind == 'rise': dy = int(70 * (1 - e))
            elif l.kind == 'slide': dx = int(-160 * (1 - e))
            elif l.kind == 'pop':
                s = 0.86 + 0.14 * e + 0.04 * math.sin(min(lt / 0.45, 1) * math.pi)
                if s != 1:
                    arr = cv2.resize(arr, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
                    dx, dy = int(l.img.width * (1 - s) / 2), int(l.img.height * (1 - s) / 2)
            comp(fr, arr, l.x + dx, l.y + dy, e)
        for a, bb, arr in caps:
            if a <= t < bb:
                comp(fr, arr, 0, CAP_Y - 130); break
        gp, gn = grains[f_i % len(grains)]
        fr = cv2.subtract(cv2.add(fr, cv2.merge([gp, gp, gp])), cv2.merge([gn, gn, gn]))
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()
    os.replace(out + '.part.mp4', out)
    return out


# ---------------------------------------------------------------- son
def build_audio(spec, durs, tmp):
    total = sum(durs); ins = []; fl = []; t = 0.0
    for k, (sc, d) in enumerate(zip(spec['scenes'], durs)):
        ins += ['-i', sc['audio']]
        fl.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=mono,highpass=f=70,adelay={int(t*1000)}:all=1,apad,atrim=0:{total}[v{k}]")
        t += d
    nv = len(durs)
    fl.append(''.join(f'[v{k}]' for k in range(nv)) + f'amix=inputs={nv}:normalize=0,volume=1.6[voice]')
    ins += ['-stream_loop', '-1', '-i', spec['music']]
    ms = spec.get('music_start', 0)
    fl.append(f"[{nv}:a]aresample=48000,atrim={ms}:{ms+total},asetpts=N/SR/TB,volume={spec.get('music_vol', 0.22)},afade=t=in:d=0.8,afade=t=out:st={total-2}:d=2[m]")
    fl.append('[voice]asplit=2[vo][vk]')
    fl.append('[m][vk]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350[md]')
    fl.append(f'[vo][md]amix=inputs=2:normalize=0,atrim=0:{total},loudnorm=I=-16:TP=-1.5:LRA=9[a]')
    out = os.path.join(tmp, 'mix.m4a')
    sh(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', ';'.join(fl), '-map', '[a]', '-ac', '2', '-c:a', 'aac', '-b:a', '256k', out])
    return out


def main(path, only=None):
    spec = json.load(open(path)); base = os.path.dirname(os.path.abspath(path))
    os.chdir(base)
    tmp = spec.get('work', os.path.join(base, '_pro4k')); os.makedirs(tmp, exist_ok=True)
    cache = os.path.join(tmp, 'cache'); os.makedirs(cache, exist_ok=True)
    scs = spec['scenes']; title = spec.get('rubrique', '')
    durs = [round(dur_of(s['audio']) + GAP, 3) for s in scs]
    # controle de mise en page avant tout rendu
    pb = []
    for i, s in enumerate(scs): pb += check_layout(layout(s, i, len(scs), title), f'scene {i+1}')
    if pb:
        print('MISE EN PAGE A CORRIGER :'); [print(' -', p) for p in pb]; sys.exit(2)
    if only is not None:  # apercu d'images fixes (rapide)
        return preview(spec, durs, tmp, cache, title)
    jobs = [(i, s, durs[i], title, len(scs), tmp, cache) for i, s in enumerate(scs)]
    with Pool(spec.get('jobs', 2)) as pool:
        parts = pool.map(render_scene, jobs, chunksize=1)
    lst = os.path.join(tmp, 'list.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    raw = os.path.join(tmp, 'video.mp4'); sh(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', raw])
    aud = build_audio(spec, durs, tmp)
    out = spec['out']
    sh(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-i', aud, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', '-shortest', out])
    # version pour la publication : 95 Mo maximum (limite des liens GitHub utilises par vidIQ)
    dur = sum(durs); kb = int(95 * 8000 / dur) - 300
    web = os.path.splitext(out)[0] + '_web.mp4'
    vf = [] if kb >= 9000 else ['-vf', 'scale=1440:2560:flags=lanczos']
    kb = min(kb, 24000)
    sh(['ffmpeg', '-y', '-v', 'error', '-i', out] + vf + ['-c:v', 'libx264', '-preset', 'medium', '-b:v', f'{kb}k', '-maxrate', f'{int(kb*1.25)}k',
        '-bufsize', f'{2*kb}k', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', web])
    print('OK', out, f'{os.path.getsize(out)/1e6:.0f} Mo (master)', '|', web, f'{os.path.getsize(web)/1e6:.0f} Mo (publication)', f'{dur:.1f} s')


def preview(spec, durs, tmp, cache, title):
    """Une image par scene, au moment ou tout est affiche (controle visuel rapide)."""
    ims = []
    for i, s in enumerate(spec['scenes']):
        s2 = dict(s); L = layout(s2, i, len(spec['scenes']), title)
        bg = next(background_frames(s2, 1, cache)) if not s2['bg'].lower().endswith(('.mp4', '.mov', '.webm')) else next(background_frames(s2, 1, cache))
        b, g, r = cv2.split(bg); lb, lg, lr = lut(); fr = cv2.merge([cv2.LUT(b, lb), cv2.LUT(g, lg), cv2.LUT(r, lr)])
        fr = (fr.astype(np.float32) * grade_maps()).astype(np.uint8)
        for l in L: comp(fr, l.arr, l.x, l.y)
        caps = caption_layers(s.get('say', ''), durs[i])
        if caps: comp(fr, caps[0][2], 0, CAP_Y - 130)
        ims.append(cv2.resize(fr, (540, 960), interpolation=cv2.INTER_AREA))
    rows = [np.hstack(ims[k:k + 4] + [np.zeros_like(ims[0])] * (4 - len(ims[k:k + 4]))) for k in range(0, len(ims), 4)]
    out = os.path.join(tmp, 'apercu.jpg'); cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('APERCU', out)


if __name__ == '__main__':
    main(sys.argv[1], 'preview' if '--apercu' in sys.argv else None)
