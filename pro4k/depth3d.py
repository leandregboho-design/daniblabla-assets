"""Relief 3D gratuit : la camera avance dans une photo fixe (MiDaS small, CPU)."""
import os, numpy as np, cv2, onnxruntime as ort
MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models', 'midas_small.onnx')
_s = None
def depth(img):
    global _s
    if _s is None: _s = ort.InferenceSession(MODEL, providers=['CPUExecutionProvider'])
    h, w = img.shape[:2]
    x = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (256, 256), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = _s.run(None, {_s.get_inputs()[0].name: x})[0][0]
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    return cv2.GaussianBlur(d, (0, 0), sigmaX=w / 180).astype(np.float32)
def frames(path, n, mode='push', W=2160, H=3840):
    img = cv2.imread(path); S = 1.10
    big = cv2.resize(img, (int(W * S), int(H * S)), interpolation=cv2.INTER_LANCZOS4)
    bh, bw = big.shape[:2]; ox, oy = (bw - W) / 2, (bh - H) / 2
    d = depth(big)[int(oy):int(oy) + H, int(ox):int(ox) + W]
    # cartes calculees a l'echelle 1/2 puis agrandies : 4x plus rapide, invisible a l'oeil
    h2, w2 = H // 2, W // 2
    yy, xx = np.mgrid[0:h2, 0:w2].astype(np.float32); xx *= 2; yy *= 2
    dc = cv2.resize(d, (w2, h2))
    for i in range(n):
        t = i / max(1, n - 1); e = t * t * (3 - 2 * t)
        if mode == 'push':
            z = 1.0 + 0.09 * e; k = 1 + (z - 1) * (0.55 + 0.9 * dc)
            mx = ox + W / 2 + (xx - W / 2) / k; my = oy + H / 2 + (yy - H / 2) / k
        elif mode == 'pull':
            z = 1.09 - 0.09 * e; k = 1 + (z - 1) * (0.55 + 0.9 * dc)
            mx = ox + W / 2 + (xx - W / 2) / k; my = oy + H / 2 + (yy - H / 2) / k
        elif mode == 'orbit':
            s = (e - 0.5) * 2; mx = ox + xx + s * 0.04 * W * (dc - 0.5); my = oy + yy
        else:
            s = (e - 0.5) * 2; mx = ox + xx; my = oy + yy + s * 0.03 * H * (dc - 0.5)
        mx = cv2.resize(mx.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
        my = cv2.resize(my.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
        yield cv2.remap(big, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
