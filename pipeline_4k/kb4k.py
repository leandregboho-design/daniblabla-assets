# Fonds animes Dani blabla en 4K (2160x3840), images ecrites une par une pour tenir en memoire
import os, sys, subprocess, json, glob, shutil
from PIL import Image, ImageFilter
S = int(os.environ.get('PRO_S', '2'))
W, H, FPS = 1080 * S, 1920 * S, 30
PH = os.environ.get('PRO_PH', '/home/claude/w45/ph/')
CL = os.environ.get('PRO_CL', '/home/claude/w45/clips/')
_cache = {}

def cover(path, over=1.22):
    key = (path, over)
    if key in _cache: return _cache[key]
    im = Image.open(path).convert('RGB')
    tw, th = int(W * over), int(H * over)
    s = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    if s > 1.15: im = im.filter(ImageFilter.UnsharpMask(radius=2 * S, percent=60, threshold=2))
    _cache.clear(); _cache[key] = im
    return im

def ease(u): return u * u * (3 - 2 * u)

def photo_frames(path, n, mode, fx=0.5, fy=0.5):
    big = cover(path, over=1.22 if mode in ('in', 'out') else 1.0)
    for i in range(n):
        u = ease(i / max(1, n - 1))
        if mode in ('in', 'out'):
            z = 1.0 + 0.16 * (u if mode == 'in' else 1 - u)
            cw = 1.2 * W / z; ch = cw * H / W
            cx = (big.width - cw) * fx; cy = (big.height - ch) * fy
        else:
            z = 1.06
            cw = big.width / z if big.width / big.height < W / H else big.height / z * W / H
            ch = cw * H / W; fw, fh = big.width - cw, big.height - ch
            if mode == 'L': cx, cy = fw * u, fh * fy
            elif mode == 'R': cx, cy = fw * (1 - u), fh * fy
            elif mode == 'up': cx, cy = fw * fx, fh * (1 - u)
            else: cx, cy = fw * fx, fh * u
        yield big.resize((W, H), Image.BICUBIC, box=(cx, cy, cx + cw, cy + ch))

def video_frames(path, n, ss=0.0):
    tmp = '/tmp/kbv4'
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    vf = f'scale=-2:{H}:flags=lanczos,crop={W}:{H},fps={FPS},unsharp=5:5:0.6:5:5:0.0,eq=contrast=1.04:saturation=1.06'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-i', path, '-t', str(n / FPS + 0.2), '-vf', vf, '-q:v', '2', tmp + '/f%05d.jpg'], check=True)
    fs = sorted(glob.glob(tmp + '/*.jpg'))[:n]
    last = None
    for f in fs: last = Image.open(f).convert('RGB'); yield last
    for _ in range(n - len(fs)): yield last

def build(outdir, segs):
    os.makedirs(outdir, exist_ok=True)
    for f in glob.glob(outdir + '/*.jpg'): os.remove(f)
    idx = 0; prev = None
    for s in segs:
        n = int(round(s['d'] * FPS))
        gen = video_frames(CL + s['src'], n, s.get('ss', 0)) if s['src'].endswith('.mp4') else photo_frames(PH + s['src'], n, s.get('m', 'in'), s.get('fx', 0.5), s.get('fy', 0.5))
        for j, im in enumerate(gen):
            if prev is not None and j < 6: im = Image.blend(prev, im, (j + 1) / 7)
            idx += 1; im.save(f'{outdir}/f{idx:05d}.jpg', quality=92)
            last = im
        prev = last
    return idx

if __name__ == '__main__':
    plan = json.load(open(sys.argv[1]))
    for name, segs in plan.items():
        n = build(os.environ.get('PRO_DIR', '/home/claude/w45/') + name, segs)
        print(name, n, round(n / FPS, 2))
