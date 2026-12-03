"""Studio Pro - master final 4K pret pour YouTube, TikTok et Facebook.

Prend la video montee (meme en 1080p) et sort un master 4K : agrandissement
Lanczos, nettete adaptative, anti-bandes, grain fin, couleurs bt709, son
normalise en deux passes (-14 LUFS Shorts, -16 LUFS videos longues), AAC 320k.
YouTube donne un meilleur debit aux videos envoyees en 4K, meme regardees en 1080p.

  python sp_master.py montage.mp4 master_4k.mp4 [--cible short|long] [--format auto|v|h] [--grain 4]
"""
import sys, json, re, argparse, subprocess


def sh(c):
    return subprocess.run(c, capture_output=True, text=True)


def master(inp, out, cible='long', fmt='auto', grain=4, crf=16):
    j = json.loads(sh(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', inp]).stdout)
    w, h = j['streams'][0]['width'], j['streams'][0]['height']
    if fmt == 'auto': fmt = 'v' if h > w else 'h'
    W, H = (2160, 3840) if fmt == 'v' else (3840, 2160)
    tgt = -14 if cible == 'short' else -16
    e = sh(['ffmpeg', '-hide_banner', '-i', inp, '-af', f'loudnorm=I={tgt}:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-']).stderr
    m = json.loads(e[e.rfind('{'):e.rfind('}') + 1])
    ln = (f"loudnorm=I={tgt}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    vf = (f"deband=1thr=0.012:2thr=0.012:3thr=0.012:range=16:blur=1,"
          f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos+accurate_rnd+full_chroma_int,crop={W}:{H},"
          f"cas=0.45" + (f",noise=c0s={grain}:c0f=t+u" if grain else '') + ",setsar=1,format=yuv420p")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', inp, '-vf', vf, '-af', ln, '-ar', '48000',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-profile:v', 'high', '-level', '5.1',
                    '-x264-params', 'aq-mode=3:deblock=-1,-1', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                    '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', out], check=True)
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('dst')
    p.add_argument('--cible', default='long', choices=['short', 'long'])
    p.add_argument('--format', default='auto', choices=['auto', 'v', 'h'])
    p.add_argument('--grain', type=int, default=4); p.add_argument('--crf', type=int, default=16)
    a = p.parse_args(); master(a.src, a.dst, a.cible, a.format, a.grain, a.crf); print('ok', a.dst)
