"""Only One In The Room - animateur de personnages gratuit (aucun credit).
A partir d'une image fixe en dessin anime a plat :
  - chaque visage est repere (faces.py) et associe a un personnage (cast, de gauche a droite) ;
  - la BOUCHE de chaque personnage s'ouvre et se ferme au rythme de SA voix (ElevenLabs), seulement quand il parle ;
  - les YEUX clignent naturellement (chacun a son rythme) ;
  - la TETE de celui qui parle hoche et s'incline, celui qui ecoute reagit legerement ;
  - tous RESPIRENT ;
  - la CAMERA glisse et zoome doucement vers celui qui parle, comme un vrai montage.

Usage (depuis finish) : render(img, out, secs, envs, cast, t0)
  envs = {"Chad": enveloppe_volume_par_image, ...}  (voir voice_env)
"""
import subprocess, numpy as np, cv2
import faces as F

try:
    import cutout
except Exception:
    cutout = None


def voice_env(voices, total, fps=30):
    """voices = [[chemin, debut, gain, qui], ...] -> {qui: enveloppe 0..1 par image}"""
    n = int(round(total * fps)) + 2
    envs = {}
    for v in voices:
        path, at = v[0], v[1]
        who = v[3] if len(v) > 3 else 'narrator'
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                             capture_output=True).stdout
        x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        hop = 16000 // fps; k = len(x) // hop
        if k == 0: continue
        r = np.sqrt((x[:k * hop].reshape(k, hop) ** 2).mean(1))
        env = envs.setdefault(who, np.zeros(n, np.float32))
        i0 = int(round(at * fps)); seg = env[i0:i0 + k]
        env[i0:i0 + len(seg)] = np.maximum(seg, r[:len(seg)])
    for who, env in envs.items():
        if env.max() > 0:
            env /= max(np.percentile(env[env > 0], 92), 1e-4)
        np.clip(env, 0, 1, out=env)
    return envs


def _skin(img, f):
    """Couleur de peau = mediane des pixels sous les yeux (on ignore les traits noirs et le blanc des yeux)."""
    d = f['d']; h, w = img.shape[:2]
    x0, x1 = int(max(0, f['cx'] - 0.6 * d)), int(min(w, f['cx'] + 0.6 * d))
    y0, y1 = int(max(0, f['cy'] + 0.3 * d)), int(min(h, f['cy'] + 0.55 * d))
    p = img[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32)
    if len(p) == 0: return np.array([180, 190, 210], np.float32)
    v = p.max(1)
    keep = p[(v > 60) & (p.min(1) < 245)]
    return np.median(keep if len(keep) > 10 else p, 0)


def _mouth_box(img, f, skin):
    """Cherche la bouche sous les yeux : trait (bouche fermee) ou forme deja ouverte. Renvoie (cx, cy, w, h, ouverte)."""
    d = f['d']; h, w = img.shape[:2]
    x0, x1 = int(f['cx'] - 0.8 * d), int(f['cx'] + 0.8 * d)
    y0, y1 = int(f['cy'] + 0.5 * d), int(f['cy'] + 1.5 * d)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
    if x1 - x0 < 6 or y1 - y0 < 6: return None
    win = img[y0:y1, x0:x1].astype(np.float32)
    diff = np.linalg.norm(win - skin, axis=2)
    m = (diff > 70).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    best = None
    W_, H_ = x1 - x0, y1 - y0
    for i in range(1, n):
        x, y, bw, bh, a = st[i]
        if x <= 1 and x + bw >= W_ - 1: continue             # contour du visage
        if bw < 0.18 * d or bw > 1.7 * d or bh > 0.8 * d: continue
        if bw < 0.9 * bh: continue                           # une bouche est plus large que haute (le nez non)
        sc = bw * 2 + a / max(d, 1) - abs(cen[i][0] - (f['cx'] - x0)) * 0.8
        if best is None or sc > best[0]: best = (sc, x + x0, y + y0, bw, bh)
    if best is None: return None
    _, x, y, bw, bh = best
    return (x + bw / 2, y + bh / 2, bw, bh, bh > 0.22 * d)


def _draw_mouth(fr, cx, cy, mw, o, d, skin):
    """Bouche ouverte facon dessin anime : interieur sombre, dents, contour net."""
    if o < 0.12: return
    ax = int(max(3, mw * (0.42 + 0.12 * o)))
    ay = int(max(2, d * 0.22 * o))
    c = (int(cx), int(cy + ay * 0.35))
    lw = max(2, int(d * 0.035))
    cv2.ellipse(fr, c, (ax + lw, ay + lw), 0, 0, 360, (28, 24, 26), -1, cv2.LINE_AA)     # contour
    cv2.ellipse(fr, c, (ax, ay), 0, 0, 360, (45, 35, 110), -1, cv2.LINE_AA)               # interieur
    if o > 0.4:   # dents du haut
        cv2.ellipse(fr, (c[0], c[1] - int(ay * 0.55)), (int(ax * 0.8), int(ay * 0.35)), 0, 0, 180, (240, 240, 245), -1, cv2.LINE_AA)
    if o > 0.6:   # langue
        cv2.ellipse(fr, (c[0], c[1] + int(ay * 0.55)), (int(ax * 0.55), int(ay * 0.35)), 0, 180, 360, (80, 80, 200), -1, cv2.LINE_AA)


def _draw_blink(fr, eye, skin, k):
    """Paupiere : recouvre l'oeil avec la couleur de peau + trait de cils."""
    x, y, w, h = eye['x'], eye['y'], eye['w'], eye['h']
    c = (int(x + w / 2), int(y + h / 2))
    lw = max(2, int(h * 0.12))
    cv2.ellipse(fr, c, (int(w * 0.62), int(h * 0.62)), 0, 0, 360, tuple(int(v) for v in skin), -1, cv2.LINE_AA)
    cv2.ellipse(fr, (c[0], c[1] + int(h * 0.1)), (int(w * 0.55), int(h * 0.18)), 0, 0, 180, (25, 22, 22), lw, cv2.LINE_AA)


def render(inp, out, secs, envs, cast=None, t0=0.0, W=2160, H=3840, fps=30, seed=0, push=0.05,
           follow=True, gesture=1.0):
    img = cv2.imread(inp, cv2.IMREAD_COLOR)
    S = 1.08
    big = cv2.resize(img, (int(W * S), int(H * S)), interpolation=cv2.INTER_LANCZOS4)
    bh, bw = big.shape[:2]
    fs = [f for f in F.faces(big) if f['cy'] < bh * 0.78]
    cast = cast or []
    if cast:   # on garde les N plus grands visages (les figurants au fond sont petits), de gauche a droite
        fs = sorted(sorted(fs, key=lambda f: -f['d'])[:len(cast)], key=lambda f: f['cx'])
    rng = np.random.default_rng(seed)
    # masque des personnages (pour la respiration)
    if cutout is not None:
        mk = cutout.mask(big).astype(np.float32) / 255.0
    else:
        mk = np.zeros((bh, bw), np.float32)
    mk = cv2.GaussianBlur(mk, (0, 0), bw / 300)
    gy, gx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    # poids de tete par visage (calcules sur une grille reduite pour aller vite)
    sm = 8
    sy, sx = np.mgrid[0:bh // sm, 0:bw // sm].astype(np.float32) * sm
    heads = []
    for k, f in enumerate(fs):
        d = f['d']
        wgt = np.exp(-(((sx - f['cx']) / (1.5 * d)) ** 2 + ((sy - (f['cy'] + 0.2 * d)) / (2.0 * d)) ** 2) / 2)
        wgt = cv2.resize(wgt, (bw, bh), interpolation=cv2.INTER_LINEAR)
        skin = _skin(big, f)
        mb = _mouth_box(big, f, skin)
        name = cast[k] if k < len(cast) else None
        mwt = None
        if mb is not None:
            mwt = np.exp(-(((sx - mb[0]) / (0.55 * mb[2] + 1)) ** 2 + ((sy - mb[1]) / (0.9 * mb[3] + 0.1 * d)) ** 2) / 2)
            mwt = cv2.resize(mwt, (bw, bh), interpolation=cv2.INTER_LINEAR)
        heads.append(dict(f=f, w=wgt, mw=mwt, wx=wgt * (gy - (f['cy'] + 1.6 * d)), wy=wgt * (gx - f['cx']), skin=skin, mouth=mb,
                          env=envs.get(name) if name else None, ph=rng.uniform(0, 6.28),
                          blinks=set(int(b * fps) for b in rng.uniform(0.4, max(secs - 0.3, 0.5), size=max(1, int(secs / 2.8))))))
    # respiration : etirement vertical leger du haut des personnages
    breath_w = mk * np.clip(1 - gy / bh, 0, 1)
    n = int(round(secs * fps))
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    camx, camy, camz = bw / 2, bh / 2, 1.0
    for fi in range(n):
        t = fi / fps; gi = int(round((t0 + t) * fps))
        mx = gx.copy(); my = gy.copy()
        my += breath_w * (0.0035 * bh * np.sin(2 * np.pi * t / 3.4))
        talk = []
        for hd in heads:
            e = float(hd['env'][gi]) if hd['env'] is not None and 0 <= gi < len(hd['env']) else 0.0
            hd['e'] = e
            d = hd['f']['d']
            # tete : hochement en parlant, petite inclinaison, ecoute = leger mouvement lent
            bob = gesture * (0.06 * d * e * abs(np.sin(2 * np.pi * t * 3.1 + hd['ph'])) + 0.015 * d * np.sin(2 * np.pi * t / 2.7 + hd['ph']))
            ang = gesture * (0.035 * e * np.sin(2 * np.pi * t * 1.3 + hd['ph']) + 0.012 * np.sin(2 * np.pi * t / 4.1 + hd['ph']))
            my -= hd['w'] * bob
            mx += hd['wx'] * ang
            my -= hd['wy'] * ang
            hd['bob'] = bob
            if hd['env'] is not None and hd['mouth'] is not None and hd['mouth'][4]:   # bouche deja ouverte : la machoire s'etire
                o = np.clip((e - 0.12) / 0.55, 0, 1) * (0.75 + 0.25 * np.sin(2 * np.pi * t * 7.3 + hd['ph']))
                mcx, mcy, mw, mh, _ = hd['mouth']
                my -= hd['mw'] * (gy - mcy) * (0.28 * o)
            if e > 0.15: talk.append(hd)
        fr = cv2.remap(big, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        for hd in heads:
            f = hd['f']; d = f['d']
            # bouche
            if hd['env'] is not None and hd['mouth'] is not None and not hd['mouth'][4]:
                o = np.clip((hd['e'] - 0.12) / 0.55, 0, 1)
                o = o * (0.75 + 0.25 * np.sin(2 * np.pi * t * 7.3 + hd['ph']))        # syllabes
                mcx, mcy, mw, mh, _ = hd['mouth']
                _draw_mouth(fr, mcx, mcy - hd['bob'], mw, o, d, hd['skin'])
            # clignement (3 images)
            if any(0 <= fi - b < 3 for b in hd['blinks']):
                for eye in f['eyes']:
                    e2 = dict(eye); e2['y'] = int(eye['y'] - hd['bob'])
                    _draw_blink(fr, e2, hd['skin'], 1)
        # camera : glisse vers celui qui parle
        if follow and talk:
            sp = max(talk, key=lambda h: h['e'])
            tx, ty, tz = sp['f']['cx'], sp['f']['cy'] + 2.0 * sp['f']['d'], 1.0 + push * 1.6
        else:
            tx, ty, tz = bw / 2, bh / 2, 1.0 + push * (t / max(secs, 0.1))
        k = 0.06
        camx += (tx - camx) * k; camy += (ty - camy) * k; camz += (tz - camz) * k
        cw, ch = W * S / camz, H * S / camz
        x0 = np.clip(camx - cw / 2, 0, bw - cw); y0 = np.clip(camy - ch / 2, 0, bh - ch)
        M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
        o = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR)
        p.stdin.write(o.tobytes())
    p.stdin.close(); p.wait()
    return dict(faces=len(fs), cast=[cast[k] if k < len(cast) else None for k in range(len(fs))])
