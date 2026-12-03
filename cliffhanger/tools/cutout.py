"""Cliffhanger Planet - detourage gratuit d'un personnage de dessin anime (isnet-anime, CPU).
Usage : python cutout.py image.png perso.png   -> PNG transparent recadre sur le personnage
"""
import os, sys
import numpy as np, cv2, onnxruntime as ort

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, '..', 'models', 'isnet-anime.onnx')
_s = None

def mask(img):
    global _s
    if _s is None:
        _s = ort.InferenceSession(MODEL, providers=['CPUExecutionProvider'])
    h, w = img.shape[:2]
    x = cv2.resize(img[:, :, ::-1], (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    x = x.transpose(2, 0, 1)[None]
    m = _s.run(None, {_s.get_inputs()[0].name: x})[0][0, 0]
    m = (m - m.min()) / (m.max() - m.min() + 1e-6)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    m = np.clip((m - 0.15) / 0.7, 0, 1)          # bords nets
    return (m * 255).astype(np.uint8)

def cutout(inp, out, crop=True):
    img = cv2.imread(inp, cv2.IMREAD_COLOR)
    a = mask(img)
    rgba = np.dstack([img, a])
    if crop:
        ys, xs = np.where(a > 20)
        if len(xs):
            p = 8
            rgba = rgba[max(ys.min() - p, 0):ys.max() + p, max(xs.min() - p, 0):xs.max() + p]
    cv2.imwrite(out, rgba)
    return out

if __name__ == '__main__':
    print('ok', cutout(sys.argv[1], sys.argv[2]))
