"""Studio Pro - mouvement de camera en relief (2.5D) a partir d'une image fixe, en 4K.

La profondeur est estimee par MiDaS (gratuit, sur l'ordinateur), puis recalee sur
les contours de l'image (filtre guide) pour eviter les halos autour des personnes.
Les plans proches bougent plus que le fond : on a l'impression d'une vraie camera.

  python sp_motion.py image_4k.png sortie.mp4 SECONDES [mouvement] [--force 1.0] [--main 0.4]
mouvements : avance, recule, gauche, droite, monte, orbite, fixe
--main ajoute un leger tremblement de camera a l'epaule (0 = trepied).
"""
import os, sys, argparse, subprocess
import numpy as np, cv2, onnxruntime as ort

HERE = os.path.dirname(os.path.abspath(__file__))
_s = None


def depth(img):
    global _s
    if _s is None:
        so = ort.SessionOptions(); so.intra_op_num_threads = os.cpu_count() or 2
        _s = ort.InferenceSession(os.path.join(HERE, '..', 'models', 'midas_small.onnx'), so, providers=['CPUExecutionProvider'])
    h, w = img.shape[:2]
    x = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (256, 256), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = _s.run(None, {_s.get_inputs()[0].name: x})[0][0]
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    # recalage sur les contours a resolution moyenne, puis agrandissement
    mw = 960; mh = int(h * mw / w)
    small = cv2.resize(img, (mw, mh), interpolation=cv2.INTER_AREA)
    d = cv2.resize(d, (mw, mh), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    try:
        d = cv2.ximgproc.guidedFilter(small, d, radius=12, eps=1e-3)
    except Exception:
        d = cv2.bilateralFilter(d, 9, 0.1, 9)
    d = cv2.GaussianBlur(d, (0, 0), 1.5)
    return np.clip(cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC), 0, 1).astype(np.float32)


def _noise(n, seed, smooth):
    rng = np.random.default_rng(seed)
    k = max(4, n // smooth + 4)
    pts = rng.standard_normal(k)
    return np.interp(np.linspace(0, k - 3, n), np.arange(k), pts)


def render(inp, out, secs, move='avance', W=None, H=None, fps=30, force=1.0, main=0.35, crf=16):
    img = cv2.imread(inp)
    if W is None: H, W = img.shape[:2]
    S = 1.10
    big = cv2.resize(img, (int(W * S), int(H * S)), interpolation=cv2.INTER_LANCZOS4)
    bh, bw = big.shape[:2]
    d = depth(big)
    ox, oy = (bw - W) / 2, (bh - H) / 2
    dc = d[int(oy):int(oy) + H, int(ox):int(ox) + W]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = max(1, int(round(secs * fps)))
    jx, jy, jr = _noise(n, 1, 18), _noise(n, 2, 18), _noise(n, 3, 24)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
                          '-color_trc', 'bt709', '-colorspace', 'bt709', out], stdin=subprocess.PIPE)
    par = (0.55 + 0.9 * dc)  # proche = 1.45, fond = 0.55
    for i in range(n):
        t = i / max(1, n - 1)
        e = t * t * (3 - 2 * t)
        s = (e - 0.5) * 2
        mx, my = xx.copy(), yy.copy()
        if move in ('avance', 'recule'):
            z = 0.085 * force * (e if move == 'avance' else 1 - e)
            k = 1 + z * par
            mx = W / 2 + (xx - W / 2) / k; my = H / 2 + (yy - H / 2) / k
        elif move in ('gauche', 'droite', 'orbite'):
            a = 0.030 * force * W * (s if move != 'gauche' else -s)
            mx = xx + a * (par - 1.0)
            if move == 'orbite':
                z = 1 + 0.03 * force * (1 - s * s) * par
                mx = W / 2 + (mx - W / 2) / z; my = H / 2 + (yy - H / 2) / z
        elif move == 'monte':
            my = yy + 0.028 * force * H * s * (par - 1.0)
        # camera a l'epaule : quelques pixels, tres lent
        if main > 0:
            amp = main * W / 900
            ang = np.deg2rad(jr[i] * 0.12 * main)
            cx, cy = mx - W / 2, my - H / 2
            mx = W / 2 + cx * np.cos(ang) - cy * np.sin(ang) + jx[i] * amp
            my = H / 2 + cx * np.sin(ang) + cy * np.cos(ang) + jy[i] * amp
        f = cv2.remap(big, (mx + ox).astype(np.float32), (my + oy).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('src'); p.add_argument('dst'); p.add_argument('secs', type=float)
    p.add_argument('move', nargs='?', default='avance', choices=['avance', 'recule', 'gauche', 'droite', 'monte', 'orbite', 'fixe'])
    p.add_argument('--force', type=float, default=1.0); p.add_argument('--main', type=float, default=0.35)
    p.add_argument('--fps', type=int, default=30)
    a = p.parse_args()
    render(a.src, a.dst, a.secs, a.move, fps=a.fps, force=a.force, main=a.main); print('ok', a.dst)
