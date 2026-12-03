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


def render(inp, out, secs, mode='push', W=2160, H=3840, fps=30):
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
        frame = cv2.remap(big, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        p.stdin.write(frame.tobytes())
    p.stdin.close(); p.wait()


if __name__ == '__main__':
    a = sys.argv
    W, H = (int(a[5]), int(a[6])) if len(a) > 6 else (2160, 3840)
    render(a[1], a[2], float(a[3]), a[4] if len(a) > 4 else 'push', W, H)
