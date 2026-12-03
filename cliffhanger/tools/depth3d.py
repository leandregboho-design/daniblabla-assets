"""Free 2.5D '3D' camera move from a still image, using MiDaS small (ONNX, CPU).
Usage: python3 depth3d.py in.png out.mp4 seconds [mode] [W H]
mode: push (dolly-in), orbit (left-right), rise (up)
"""
import sys, subprocess, numpy as np, cv2, onnxruntime as ort, os

MODEL = os.path.join(os.path.dirname(__file__), '..', 'models', 'midas_small.onnx')
_sess = None


def depth(img):
    global _sess
    if _sess is None:
        _sess = ort.InferenceSession(MODEL, providers=['CPUExecutionProvider'])
    h, w = img.shape[:2]
    x = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (256, 256), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255.0
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    d = _sess.run(None, {_sess.get_inputs()[0].name: x})[0][0]
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)  # 1 = near
    d = cv2.GaussianBlur(d, (0, 0), sigmaX=w / 200)
    return d.astype(np.float32)


def _particles(n, W, H, rng):
    return dict(x=rng.uniform(0, W, n), y=rng.uniform(0, H, n), z=rng.uniform(0.2, 1, n),
                vx=rng.normal(0, 4, n), vy=rng.normal(-6, 4, n), ph=rng.uniform(0, 6.28, n))


def render(inp, out, secs, mode='push', W=2160, H=3840, fps=30, fx=True, dust=70, dof=0.9, shake=1.0, seed=0):
    """fx=True ajoute le rendu cinema gratuit : profondeur de champ (arriere-plan flou selon la
    profondeur), poussiere en suspension eclairee, micro-mouvement de camera a l'epaule, respiration de lumiere."""
    img = cv2.imread(inp)
    # work at output size, oversized 12% for margins
    S = 1.12
    big = cv2.resize(img, (int(W * S), int(H * S)), interpolation=cv2.INTER_LANCZOS4)
    d = depth(big)
    bh, bw = big.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ox, oy = (bw - W) / 2, (bh - H) / 2
    n = int(round(secs * fps))
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    dc = d[int(oy):int(oy) + H, int(ox):int(ox) + W]
    rng = np.random.default_rng(seed)
    if fx:
        soft = cv2.GaussianBlur(big, (0, 0), W / 300)              # version floue pour la profondeur de champ
        focus = float(np.percentile(dc, 92))                      # mise au point sur le plan le plus proche
        mask = np.clip((focus - dc) * 2.2, 0, 1) * dof            # loin du sujet = flou
        mask = cv2.GaussianBlur(mask, (0, 0), W / 150).astype(np.float32)
        mask3 = cv2.merge([mask, mask, mask]); inv3 = (1.0 - mask3).astype(np.float32)
        P = _particles(dust, W, H, rng)
        lw, lh = W // 4, H // 4
        base = big[int(oy):int(oy) + H, int(ox):int(ox) + W]
        lum = cv2.resize(cv2.GaussianBlur(cv2.resize(base, (lw, lh)), (0, 0), 20), (W, H)).astype(np.float32) * 0.9 + 25
    for i in range(n):
        t = i / max(1, n - 1)
        e = t * t * (3 - 2 * t)  # smoothstep
        if mode == 'push':
            z = 1.0 + 0.10 * e  # zoom in, near layers grow more
            k = 1 + (z - 1) * (0.6 + 0.8 * dc)
            mx = ox + W / 2 + (xx - W / 2) / k
            my = oy + H / 2 + (yy - H / 2) / k
        elif mode == 'orbit':
            s = (e - 0.5) * 2
            mx = ox + xx + s * 0.045 * W * (dc - 0.5)
            my = oy + yy
        else:  # rise
            s = (e - 0.5) * 2
            mx = ox + xx
            my = oy + yy + s * 0.035 * H * (dc - 0.5)
        if fx and shake:   # camera a l'epaule tres legere
            tt = i / fps
            mx = mx + shake * (W / 900) * (np.sin(tt * 1.3) + 0.5 * np.sin(tt * 2.9 + 1))
            my = my + shake * (H / 1600) * (np.sin(tt * 1.1 + 2) + 0.5 * np.sin(tt * 3.3))
        mx32, my32 = mx.astype(np.float32), my.astype(np.float32)
        frame = cv2.remap(big, mx32, my32, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if fx:
            frame = frame.astype(np.float32)
            if dof:
                fs = cv2.remap(soft, mx32, my32, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
                frame = cv2.add(cv2.multiply(frame, inv3), cv2.multiply(fs, mask3))
            if dust:
                layer = np.zeros((lh, lw), np.float32)
                tt = i / fps
                for k in range(dust):
                    x = (P['x'][k] + P['vx'][k] * tt * 6) % W / 4
                    y = (P['y'][k] + P['vy'][k] * tt * 6) % H / 4
                    r = 0.6 + 2.2 * P['z'][k]
                    a = (0.35 + 0.65 * P['z'][k]) * (0.6 + 0.4 * np.sin(tt * 2 + P['ph'][k]))
                    cv2.circle(layer, (int(x), int(y)), int(round(r)), a, -1, cv2.LINE_AA)
                layer = cv2.GaussianBlur(layer, (0, 0), 1.2)
                layer = cv2.resize(layer, (W, H), interpolation=cv2.INTER_LINEAR)
                frame = cv2.add(frame, cv2.multiply(lum, cv2.merge([layer, layer, layer])))
            breath = 1 + 0.025 * np.sin(i / fps * 0.9)               # lumiere qui respire
            frame = cv2.convertScaleAbs(frame, alpha=breath)
        p.stdin.write(frame.tobytes())
    p.stdin.close(); p.wait()


if __name__ == '__main__':
    a = sys.argv
    W, H = (int(a[5]), int(a[6])) if len(a) > 6 else (2160, 3840)
    render(a[1], a[2], float(a[3]), a[4] if len(a) > 4 else 'push', W, H)
