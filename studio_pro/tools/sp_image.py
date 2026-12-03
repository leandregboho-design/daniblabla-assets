"""Studio Pro - images en 4K, gratuit, sur l'ordinateur.

Etapes : agrandissement IA (Real-ESRGAN photo ou dessin anime), melange naturel
avec l'original pour eviter l'effet plastique, etalonnage type cinema,
contraste local, halo des hautes lumieres, vignettage, aberration discrete
sur les bords et grain de pellicule a la bonne taille pour la 4K.

  python sp_image.py entree.jpg sortie.png [--format v|h|carre] [--style photo|anime]
                      [--look naturel|cinema|nuit|chaud|froid|doc] [--fhd]
  python sp_image.py dossier_in dossier_out ...  (tout un dossier)
"""
import os, sys, glob, argparse
import numpy as np, cv2, onnxruntime as ort

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(HERE, '..', 'models')
FORMATS = {'v': (2160, 3840), 'h': (3840, 2160), 'carre': (2160, 2160)}
_S = {}


def session(name):
    if name not in _S:
        so = ort.SessionOptions(); so.intra_op_num_threads = os.cpu_count() or 2
        _S[name] = ort.InferenceSession(os.path.join(MODELS, name), so, providers=['CPUExecutionProvider'])
    return _S[name]


def sr_x4(img, model, tile=320, pad=16):
    """BGR uint8 -> BGR float32 0..1 agrandi x4. Tuiles avec recouvrement fondu (pas de couture)."""
    s = session(model)
    h, w = img.shape[:2]
    rgb = img[:, :, ::-1].astype(np.float32) / 255.0
    out = np.zeros((h * 4, w * 4, 3), np.float32); wsum = np.zeros((h * 4, w * 4, 1), np.float32)
    step = tile - 2 * pad
    ys = list(range(0, max(h - tile, 0) + 1, step)) or [0]
    xs = list(range(0, max(w - tile, 0) + 1, step)) or [0]
    if ys[-1] + tile < h: ys.append(h - tile)
    if xs[-1] + tile < w: xs.append(w - tile)
    for y in ys:
        for x in xs:
            y0, x0 = max(y, 0), max(x, 0); y1, x1 = min(y0 + tile, h), min(x0 + tile, w)
            t = np.ascontiguousarray(rgb[y0:y1, x0:x1].transpose(2, 0, 1)[None])
            r = s.run(None, {'input': t})[0][0].transpose(1, 2, 0)
            th, tw = r.shape[:2]
            # poids en rampe sur les bords de la tuile pour fondre les jointures
            wy = np.minimum(np.arange(th) + 1, np.arange(th)[::-1] + 1).astype(np.float32)
            wx = np.minimum(np.arange(tw) + 1, np.arange(tw)[::-1] + 1).astype(np.float32)
            m = np.minimum(np.minimum.outer(wy, wx) / (pad * 4), 1.0)[..., None]
            out[y0 * 4:y0 * 4 + th, x0 * 4:x0 * 4 + tw] += r * m
            wsum[y0 * 4:y0 * 4 + th, x0 * 4:x0 * 4 + tw] += m
    return np.clip(out / np.maximum(wsum, 1e-6), 0, 1)[:, :, ::-1]


def fit(img, W, H):
    h, w = img.shape[:2]; k = max(W / w, H / h)
    nw, nh = max(W, round(w * k)), max(H, round(h * k))
    r = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LANCZOS4)
    x, y = (nw - W) // 2, (nh - H) // 2
    return r[y:y + H, x:x + W]


def upscale(img, W, H, style='photo', naturel=0.22):
    """Rend une image float 0..1 exactement W x H, agrandie par IA si besoin."""
    h, w = img.shape[:2]
    need = max(W / w, H / h)
    if need <= 1.02:
        return fit(img, W, H).astype(np.float32) / 255.0
    # on ne grossit jamais une image deja grande : si elle depasse 1/2 de la cible, IA puis reduction (sur-echantillonnage)
    base = img if need <= 4 else fit(img, int(W / 4) + 1, int(H / 4) + 1)
    if base.shape[0] * base.shape[1] > 2_600_000:  # limite memoire : 4x de 2,6 Mpx = 41 Mpx
        k = (2_600_000 / (base.shape[0] * base.shape[1])) ** 0.5
        base = cv2.resize(base, (int(base.shape[1] * k), int(base.shape[0] * k)), interpolation=cv2.INTER_AREA)
    model = 'realesr_animevideov3_x4.onnx' if style == 'anime' else 'photo_x4_doux.onnx'
    big = sr_x4(base, model)
    big = fit((big * 255).astype(np.float32), W, H) / 255.0
    if style == 'photo' and naturel > 0:
        # on remet un peu de l'original (agrandi classiquement) : texture reelle, pas de peau en plastique
        lz = fit(img, W, H).astype(np.float32) / 255.0
        big = big * (1 - naturel) + lz * naturel
    return np.clip(big, 0, 1).astype(np.float32)


LOOKS = {
    #          contraste  sat   ombres(BGR)            lumieres(BGR)        vignette halo grain
    'naturel': (0.10, 1.02, (0.000, 0.000, 0.000), (0.000, 0.000, 0.000), 0.10, 0.06, 0.020),
    'cinema':  (0.18, 0.96, (0.030, 0.012, -0.012), (-0.018, 0.004, 0.022), 0.20, 0.10, 0.026),
    'nuit':    (0.20, 0.85, (0.050, 0.020, -0.010), (0.010, 0.010, 0.000), 0.30, 0.16, 0.032),
    'chaud':   (0.12, 1.06, (0.000, 0.008, 0.020), (-0.020, 0.006, 0.030), 0.14, 0.10, 0.022),
    'froid':   (0.14, 0.92, (0.035, 0.010, -0.010), (0.020, 0.008, -0.010), 0.16, 0.06, 0.022),
    'doc':     (0.08, 0.98, (0.010, 0.005, 0.000), (0.000, 0.004, 0.008), 0.08, 0.04, 0.018),
}


def grade(x, look='cinema', style='photo', seed=0):
    """Etalonnage. x float BGR 0..1 (taille finale)."""
    c, sat, sh, hi, vig, halo, grain = LOOKS[look]
    H, W = x.shape[:2]
    # contraste local (clarte), adapte a la taille de l'image
    lab = cv2.cvtColor((x * 255).astype(np.uint8), cv2.COLOR_BGR2LAB)
    cl = cv2.createCLAHE(clipLimit=1.4, tileGridSize=(8, 8)).apply(lab[:, :, 0])
    L = lab[:, :, 0].astype(np.float32) * 0.75 + cl.astype(np.float32) * 0.25
    lab[:, :, 0] = np.clip(L, 0, 255).astype(np.uint8)
    x = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR).astype(np.float32) / 255.0
    # courbe en S douce, noirs legerement releves (rendu pellicule, pas numerique)
    x = x + 2.0 * c * x * (1 - x) * (2 * x - 1)
    x = 0.012 + x * 0.985
    # saturation
    g = x.mean(axis=2, keepdims=True)
    x = g + (x - g) * sat
    # couleur dans les ombres et les lumieres (split toning)
    lum = x.mean(axis=2, keepdims=True)
    x = x + np.array(sh, np.float32) * (1 - lum) ** 2 + np.array(hi, np.float32) * lum ** 2
    if style == 'photo':
        # halo autour des hautes lumieres (comme une vraie optique)
        if halo > 0:
            hl = np.clip((x - 0.78) / 0.22, 0, 1)
            sig = max(W, H) / 220
            bl = cv2.GaussianBlur(hl, (0, 0), sig) * np.array([0.6, 0.8, 1.0], np.float32)
            x = 1 - (1 - x) * (1 - bl * halo)
        # aberration chromatique tres legere vers les bords
        k = 0.0009
        M = lambda s: np.float32([[s, 0, (1 - s) * W / 2], [0, s, (1 - s) * H / 2]])
        x[:, :, 2] = cv2.warpAffine(x[:, :, 2], M(1 + k), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        x[:, :, 0] = cv2.warpAffine(x[:, :, 0], M(1 - k), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # vignettage
    if vig > 0:
        yy, xx = np.ogrid[-1:1:H * 1j, -1:1:W * 1j]
        r = np.sqrt(xx * xx * (W / max(W, H)) ** 2 + yy * yy * (H / max(W, H)) ** 2) / 0.75
        x = x * (1 - vig * np.clip(r - 0.55, 0, 1) ** 2)[..., None]
    # nettete finale fine (rayon adapte a la 4K)
    bl = cv2.GaussianBlur(x, (0, 0), max(W, H) / 2400)
    x = x + 0.35 * (x - bl)
    # grain de pellicule : surtout dans les tons moyens, grain d'environ 2 px en 4K
    if grain > 0 and style == 'photo':
        rng = np.random.default_rng(seed)
        n = rng.standard_normal((H // 2 + 1, W // 2 + 1)).astype(np.float32)
        n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
        lum = x.mean(axis=2, keepdims=True)
        x = x + n * grain * (0.35 + 1.3 * lum * (1 - lum))
    return np.clip(x, 0, 1)


def dither_u8(x, seed=1):
    """Conversion 8 bits avec un tramage invisible : supprime les bandes dans les degrades (ciel, nuit)."""
    rng = np.random.default_rng(seed)
    return np.clip(x * 255 + rng.uniform(-0.5, 0.5, x.shape[:2])[..., None], 0, 255).astype(np.uint8)


def process(inp, out, fmt='v', style='photo', look='cinema', fhd=False, naturel=0.22):
    W, H = FORMATS[fmt]
    if fhd: W, H = W // 2, H // 2
    img = cv2.imread(inp, cv2.IMREAD_COLOR)
    if img is None: raise SystemExit(f'image illisible: {inp}')
    x = upscale(img, W, H, style, naturel)
    x = grade(x, look, style, seed=abs(hash(os.path.basename(inp))) % 10000)
    cv2.imwrite(out, dither_u8(x), [cv2.IMWRITE_PNG_COMPRESSION, 3])
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('src'); p.add_argument('dst')
    p.add_argument('--format', default='v', choices=FORMATS)
    p.add_argument('--style', default='photo', choices=['photo', 'anime'])
    p.add_argument('--look', default='cinema', choices=list(LOOKS))
    p.add_argument('--fhd', action='store_true')
    p.add_argument('--naturel', type=float, default=0.22)
    a = p.parse_args()
    if os.path.isdir(a.src):
        os.makedirs(a.dst, exist_ok=True)
        for f in sorted(glob.glob(os.path.join(a.src, '*'))):
            if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                o = os.path.join(a.dst, os.path.splitext(os.path.basename(f))[0] + '.png')
                process(f, o, a.format, a.style, a.look, a.fhd, a.naturel); print('ok', o)
    else:
        process(a.src, a.dst, a.format, a.style, a.look, a.fhd, a.naturel); print('ok', a.dst)
