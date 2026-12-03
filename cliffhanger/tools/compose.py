"""Cliffhanger Planet - compositeur de scenes gratuit (aucun credit Kling).
Reutilise un decor deja genere + des personnages detoures pour fabriquer une NOUVELLE image 4K.

Usage : python compose.py scene.json
scene.json :
{
  "bg": "decor.png",                 # decor (sera agrandi en 4K par upscale.py s'il est petit)
  "out": "scene.png",
  "size": [2160, 3840],              # ou [1080, 1920]
  "light": "night",                  # night | alarm | flashlight | dawn | dark | none
  "bg_blur": 0,                      # flou du decor (profondeur de champ), ex 6
  "zoom": 1.0, "pan": [0.5, 0.5],    # recadrage du decor (1.0 = tout, 1.3 = plus serre)
  "chars": [
    {"src": "marcus_cut.png", "x": 0.35, "y": 0.92, "h": 0.62, "flip": false, "shadow": true}
  ],                                 # x = centre (0-1), y = position des pieds (0-1), h = hauteur relative
  "glow": [[0.7, 0.3, 0.25, [255,200,120]]]   # halos de lumiere [x, y, rayon, couleur RGB]
}
"""
import os, sys, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import upscale

LIGHTS = {  # multiplicateurs BGR + vignette
    'night':      ((1.10, 0.92, 0.78), 0.55),
    'alarm':      ((0.70, 0.70, 1.35), 0.60),
    'flashlight': ((0.80, 0.95, 1.12), 0.80),
    'dawn':       ((0.85, 0.98, 1.15), 0.30),
    'dark':       ((0.75, 0.70, 0.70), 0.85),
    'none':       ((1.0, 1.0, 1.0), 0.0),
}

def load_bg(p, W, H, zoom=1.0, pan=(0.5, 0.5)):
    img = cv2.imread(p, cv2.IMREAD_COLOR)
    h, w = img.shape[:2]
    if max(W / w, H / h) * zoom > 1.05:            # trop petit -> upscale gratuit
        tmp = p + '.up.png'
        if not os.path.exists(tmp):
            upscale.upscale(p, tmp, W, H)
        img = cv2.imread(tmp)
    img = upscale.fit(img, int(W * zoom), int(H * zoom))
    x = int((img.shape[1] - W) * pan[0]); y = int((img.shape[0] - H) * pan[1])
    return img[y:y + H, x:x + W].astype(np.float32)

def paste(canvas, spr, cx, foot, hh, flip, shadow, tint):
    H, W = canvas.shape[:2]
    th = int(hh * H); k = th / spr.shape[0]
    s = cv2.resize(spr, (max(int(spr.shape[1] * k), 1), th), interpolation=cv2.INTER_LANCZOS4 if k > 1 else cv2.INTER_AREA)
    if flip: s = s[:, ::-1]
    rgb = s[:, :, :3].astype(np.float32) * np.array(tint, np.float32)
    a = (s[:, :, 3:].astype(np.float32) / 255.0)
    x0 = int(cx * W - s.shape[1] / 2); y0 = int(foot * H - s.shape[0])
    if shadow:   # ombre au sol, ellipse floue
        sh = np.zeros((H, W), np.float32)
        cv2.ellipse(sh, (int(cx * W), int(foot * H)), (int(s.shape[1] * 0.45), int(th * 0.035)), 0, 0, 360, 1, -1)
        sh = cv2.GaussianBlur(sh, (0, 0), th * 0.02)[..., None] * 0.55
        canvas *= (1 - sh)
    xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x0 + s.shape[1], W), min(y0 + s.shape[0], H)
    if xb <= xa or yb <= ya: return canvas
    sa = a[ya - y0:yb - y0, xa - x0:xb - x0]; sr = rgb[ya - y0:yb - y0, xa - x0:xb - x0]
    canvas[ya:yb, xa:xb] = sr * sa + canvas[ya:yb, xa:xb] * (1 - sa)
    return canvas

def compose(cfg):
    W, H = cfg.get('size', [2160, 3840])
    tint, vig = LIGHTS[cfg.get('light', 'none')]
    img = load_bg(cfg['bg'], W, H, cfg.get('zoom', 1.0), cfg.get('pan', (0.5, 0.5)))
    if cfg.get('bg_blur'):
        img = cv2.GaussianBlur(img, (0, 0), cfg['bg_blur'] * W / 1080)
    img *= np.array(tint, np.float32)
    for c in cfg.get('chars', []):
        spr = cv2.imread(c['src'], cv2.IMREAD_UNCHANGED)
        if spr.shape[2] == 3:   # pas encore detoure -> on detoure
            import cutout
            p = c['src'] + '.cut.png'; cutout.cutout(c['src'], p); spr = cv2.imread(p, -1)
        img = paste(img, spr, c.get('x', 0.5), c.get('y', 0.92), c.get('h', 0.6),
                    c.get('flip', False), c.get('shadow', True), [t * 0.5 + 0.5 for t in tint])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for gx, gy, r, col in cfg.get('glow', []):
        d = np.exp(-(((xx - gx * W) ** 2 + (yy - gy * H) ** 2) / (2 * (r * W) ** 2)))[..., None]
        img += d * np.array(col[::-1], np.float32) * 0.6
    if vig:
        d = np.sqrt(((xx / W - 0.5) * 1.6) ** 2 + ((yy / H - 0.5) * 1.1) ** 2)
        img *= (1 - vig * np.clip(d - 0.25, 0, 1))[..., None]
    img += np.random.default_rng(1).normal(0, 2.2, img.shape).astype(np.float32)  # grain leger
    out = np.clip(img, 0, 255).astype(np.uint8)
    cv2.imwrite(cfg['out'], out, [cv2.IMWRITE_PNG_COMPRESSION, 3])
    return cfg['out']

if __name__ == '__main__':
    print('ok', compose(json.load(open(sys.argv[1]))))
