"""Cliffhanger Planet - upscaler gratuit (aucun credit).
Agrandit une image x4 avec Real-ESRGAN animevideov3 (ONNX, CPU), par tuiles,
puis la cadre au format voulu (1080x1920 Full HD ou 2160x3840 4K).

Usage :
  python upscale.py entree.png sortie.png            -> 4K vertical 2160x3840
  python upscale.py entree.png sortie.png --fhd      -> Full HD 1080x1920
  python upscale.py dossier_in dossier_out [--fhd]   -> tout un dossier
"""
import os, sys, glob
import numpy as np, cv2, onnxruntime as ort

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, '..', 'models', 'realesr_animevideov3_x4.onnx')
_sess = None

def session():
    global _sess
    if _sess is None:
        so = ort.SessionOptions(); so.intra_op_num_threads = os.cpu_count() or 2
        _sess = ort.InferenceSession(MODEL, so, providers=['CPUExecutionProvider'])
    return _sess

def sr_x4(img, tile=256, pad=12):
    """img BGR uint8 -> BGR uint8 x4, par tuiles avec recouvrement."""
    s = session(); name = s.get_inputs()[0].name
    h, w = img.shape[:2]
    rgb = img[:, :, ::-1].astype(np.float32) / 255.0
    out = np.zeros((h * 4, w * 4, 3), np.float32)
    for y in range(0, h, tile):
        for x in range(0, w, tile):
            y0, x0 = max(y - pad, 0), max(x - pad, 0)
            y1, x1 = min(y + tile + pad, h), min(x + tile + pad, w)
            t = rgb[y0:y1, x0:x1].transpose(2, 0, 1)[None]
            r = s.run(None, {name: np.ascontiguousarray(t)})[0][0].transpose(1, 2, 0)
            ty, tx = (y - y0) * 4, (x - x0) * 4
            th, tw = min(tile, h - y) * 4, min(tile, w - x) * 4
            out[y * 4:y * 4 + th, x * 4:x * 4 + tw] = r[ty:ty + th, tx:tx + tw]
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)[:, :, ::-1]

def fit(img, W, H):
    """Remplit W x H (recadrage centre, sans deformation)."""
    h, w = img.shape[:2]; k = max(W / w, H / h)
    nw, nh = round(w * k), round(h * k)
    interp = cv2.INTER_AREA if k < 1 else cv2.INTER_LANCZOS4
    r = cv2.resize(img, (nw, nh), interpolation=interp)
    x, y = (nw - W) // 2, (nh - H) // 2
    return r[y:y + H, x:x + W]

def upscale(inp, out, W=2160, H=3840):
    img = cv2.imread(inp, cv2.IMREAD_COLOR)
    h, w = img.shape[:2]
    # on travaille a ~1/4 de la cible pour que le x4 tombe juste
    need = max(W / w, H / h)
    if need > 1.05:
        base = fit(img, W // 2, H // 2) if need < 2 else fit(img, W // 4, H // 4)
        img = sr_x4(base)
    img = fit(img, W, H)
    # petit renforcement des contours, sans halo
    blur = cv2.GaussianBlur(img, (0, 0), 1.0)
    img = cv2.addWeighted(img, 1.25, blur, -0.25, 0)
    cv2.imwrite(out, img, [cv2.IMWRITE_PNG_COMPRESSION, 3])
    return out

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    W, H = (1080, 1920) if '--fhd' in sys.argv else (2160, 3840)
    src, dst = a[0], a[1]
    if os.path.isdir(src):
        os.makedirs(dst, exist_ok=True)
        for f in sorted(glob.glob(os.path.join(src, '*'))):
            if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                o = os.path.join(dst, os.path.splitext(os.path.basename(f))[0] + '.png')
                upscale(f, o, W, H); print('ok', o)
    else:
        upscale(src, dst, W, H); print('ok', dst)
