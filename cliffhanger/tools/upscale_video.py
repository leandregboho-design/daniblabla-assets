"""Cliffhanger Planet - agrandit un clip video (ex. Kling 720p) en vraie 4K avec Real-ESRGAN, image par image.
Gratuit, mais lent sur CPU (environ 10 s par image, soit 5 a 15 min pour un clip de 3-4 s) : a reserver au plan fort de l'episode.
Permet de commander les clips Kling en 720p (moins cher) et de les sortir quand meme en 4K nette.

Usage : python upscale_video.py clip_720p.mp4 clip_4k.mp4
"""
import os, sys, subprocess, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import upscale

W, H = 2160, 3840

def main(inp, out):
    info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                      'stream=width,height,r_frame_rate', '-of', 'json', inp], capture_output=True, text=True).stdout)['streams'][0]
    fps = info['r_frame_rate']
    # on reduit d'abord a 540x960 (le x4 tombe pile sur 2160x3840)
    rd = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', inp, '-vf',
                           f'scale={W//4}:{H//4}:force_original_aspect_ratio=increase:flags=area,crop={W//4}:{H//4}',
                           '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', fps,
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n = 0; fsz = (W // 4) * (H // 4) * 3; prev = None
    while True:
        buf = rd.stdout.read(fsz)
        if len(buf) < fsz: break
        fr = np.frombuffer(buf, np.uint8).reshape(H // 4, W // 4, 3)
        up = upscale.sr_x4(fr).astype(np.float32)
        if prev is not None:  # lissage temporel leger : evite le scintillement des details
            up = 0.85 * up + 0.15 * prev
        prev = up
        wr.stdin.write(up.clip(0, 255).astype(np.uint8).tobytes()); n += 1
        if n % 24 == 0: print('images', n, flush=True)
    wr.stdin.close(); wr.wait(); rd.wait()
    print('ok', out, n, 'images')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
