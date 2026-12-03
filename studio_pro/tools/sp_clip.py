"""Studio Pro - passe un clip video (Kling, stock, telephone) en 4K propre.

Mode rapide (par defaut, quelques secondes) : nettoyage leger des artefacts de
compression, suppression des bandes dans les degrades, agrandissement Lanczos,
nettete adaptative (CAS), grain fin anime et couleurs bt709.
Mode --ia (lent, a lancer la nuit) : chaque image agrandie par Real-ESRGAN.

  python sp_clip.py clip.mp4 sortie_4k.mp4 [--format v|h] [--ia] [--style photo|anime] [--fps 30]
"""
import os, sys, argparse, subprocess, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FORMATS = {'v': (2160, 3840), 'h': (3840, 2160), 'carre': (2160, 2160)}
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p',
       '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709']


def probe(path):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=width,height,r_frame_rate:format=duration', '-of', 'json', path],
                                  capture_output=True, text=True).stdout)
    s = j['streams'][0]; a, b = s['r_frame_rate'].split('/')
    return s['width'], s['height'], float(a) / float(b), float(j['format']['duration'])


def fast(inp, out, W, H, fps, style):
    grain = 'noise=c0s=5:c0f=t+u,' if style == 'photo' else ''
    vf = (f"hqdn3d=1.2:1.2:3:3,deband=1thr=0.015:2thr=0.015:3thr=0.015:range=16:blur=1,"
          f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos+accurate_rnd+full_chroma_int,"
          f"crop={W}:{H},cas=0.55,{grain}fps={fps},setsar=1,format=yuv420p")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', inp, '-an', '-vf', vf] + ENC + [out], check=True)


def ai(inp, out, W, H, fps, style):
    import sp_image
    w, h, _, _ = probe(inp)
    model = 'realesr_animevideov3_x4.onnx' if style == 'anime' else 'photo_x4_doux.onnx'
    # on ramene chaque image au quart de la cible, puis x4 par IA
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', inp, '-vf',
                            f'scale={W // 4}:{H // 4}:force_original_aspect_ratio=increase:flags=lanczos,crop={W // 4}:{H // 4},fps={fps}',
                            '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps),
                            '-i', '-', '-vf', 'cas=0.3' + (',noise=c0s=4:c0f=t+u' if style == 'photo' else '')] + ENC + [out], stdin=subprocess.PIPE)
    fs = (W // 4) * (H // 4) * 3; n = 0
    while True:
        b = dec.stdout.read(fs)
        if len(b) < fs: break
        f = np.frombuffer(b, np.uint8).reshape(H // 4, W // 4, 3)
        y = sp_image.sr_x4(f, model)
        y = cv2.resize(y, (W, H), interpolation=cv2.INTER_CUBIC) if y.shape[:2] != (H, W) else y
        enc.stdin.write((y * 255 + 0.5).astype(np.uint8).tobytes()); n += 1
        if n % 10 == 0: print('image', n, flush=True)
    enc.stdin.close(); enc.wait(); dec.wait()


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('src'); p.add_argument('dst')
    p.add_argument('--format', default='v', choices=FORMATS)
    p.add_argument('--style', default='photo', choices=['photo', 'anime'])
    p.add_argument('--ia', action='store_true'); p.add_argument('--fps', type=int, default=30)
    a = p.parse_args()
    W, H = FORMATS[a.format]
    (ai if a.ia else fast)(a.src, a.dst, W, H, a.fps, a.style); print('ok', a.dst)
