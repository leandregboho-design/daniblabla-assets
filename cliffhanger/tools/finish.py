"""Cliffhanger Planet free finishing pipeline (no credits).
Builds the episode from scenes + voice + music + sfx, adds captions and badges,
then enhances and upscales to 4K (2160x3840) with ffmpeg.
Usage: python3 finish.py episode.json
"""
import json, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
import depth3d, upscale

FONT_DIR = os.path.join(os.path.dirname(__file__), '..', 'fonts')
W0, H0, FPS = 1080, 1920, 30


def run(cmd):
    subprocess.run(cmd, check=True)


def build_scene(i, sc, tmp):
    out = os.path.join(tmp, f's{i:02d}.mp4')
    d = sc['dur']
    if sc['type'] == 'image':
        src = sc['src']
        if W0 >= 2160:  # 4K natif : image agrandie gratuitement par Real-ESRGAN (mise en cache)
            up = os.path.splitext(src)[0] + '_4k.png'
            if not os.path.exists(up):
                upscale.upscale(src, up, W0, H0)
            src = up
        depth3d.render(src, out, d, sc.get('motion', 'push'), W0, H0, FPS, fx=sc.get('fx', True), dust=sc.get('dust', 70), dof=sc.get('dof', 0.9), shake=sc.get('shake', 1.0), seed=i)
    else:
        ss = sc.get('from', 0)
        vf = f"scale={W0}:{H0}:force_original_aspect_ratio=increase:flags=lanczos,crop={W0}:{H0},fps={FPS},setsar=1"
        # if clip shorter than needed, slow it slightly
        info = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', sc['src']], capture_output=True, text=True).stdout
        avail = float(info.strip()) - ss
        if avail < d:
            vf = f"setpts=PTS*{d/avail:.4f}," + vf
        run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(ss), '-i', sc['src'], '-t', f'{d:.3f}', '-an', '-vf', vf,
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out])
    return out


def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def make_ass(ep, path, total):
    W, H = 2160, 3840
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Anton,235,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,2,0,1,14,5,5,120,120,0
Style: Day,Anton,210,&H004AD5FF,&H004AD5FF,&H00000000,&HE6000000,0,0,0,0,100,100,4,0,3,30,0,8,0,0,170
Style: End,Anton,200,&H00FFFFFF,&H00FFFFFF,&H002020C8,&H002020C8,0,0,0,0,100,100,2,0,3,40,0,8,0,0,260

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    end_at = ep['end_card_at']
    ev.append(f"Dialogue: 2,{ass_time(0)},{ass_time(end_at)},Day,,0,0,0,,DAY {ep['day']}")
    ev.append(f"Dialogue: 2,{ass_time(end_at)},{ass_time(total)},End,,0,0,0,,{ep['end_text']}")
    # word-by-word captions, chunks of up to 3 words, current word yellow
    for text, st, du in ep['lines']:
        clean = re.sub(r'\[[^\]]*\]', '', text).strip()
        words = clean.split()
        if not words:
            continue
        weights = [max(2, len(w)) for w in words]
        tot = sum(weights); t = st; times = []
        for w, wt in zip(words, weights):
            dd = du * wt / tot; times.append((t, t + dd)); t += dd
        chunks = [list(range(k, min(k + 3, len(words)))) for k in range(0, len(words), 3)]
        for ch in chunks:
            for wi in ch:
                a, b = times[wi]
                parts = []
                for wj in ch:
                    w = words[wj].upper().replace('{', '').replace('}', '')
                    parts.append('{\\c&H004AD5FF&}' + w + '{\\c&H00FFFFFF&}' if wj == wi else w)
                pos = f"{{\\pos({W//2},{int(H*0.66)})}}"
                ev.append(f"Dialogue: 1,{ass_time(a)},{ass_time(min(b, end_at))},Cap,,0,0,0,,{pos}" + ' '.join(parts))
    open(path, 'w').write(hdr + '\n'.join(ev) + '\n')


def main(cfg):
    global W0, H0
    ep = json.load(open(cfg))
    if ep.get('native4k', True):
        W0, H0 = 2160, 3840
    tmp = tempfile.mkdtemp(prefix='cp_')
    parts = [build_scene(i, sc, tmp) for i, sc in enumerate(ep['scenes'])]
    lst = os.path.join(tmp, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    raw = os.path.join(tmp, 'raw.mp4')
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', raw])
    total = sum(s['dur'] for s in ep['scenes'])
    ass = os.path.join(tmp, 'cap.ass')
    make_ass(ep, ass, total)
    # audio : voix (un fichier, ou une liste de repliques ElevenLabs [chemin, debut, gain]) + musique baissee sous la voix + bruitages
    if ep.get('voices'):
        ins = []
        vparts = []
        for k, (path, at, gain) in enumerate(ep['voices']):
            ins += ['-i', path]
            vparts.append(f"[{k}:a]aresample=48000,volume={gain},adelay={int(at*1000)}:all=1[vv{k}]")
        nv = len(ep['voices'])
        fl = vparts + [''.join(f'[vv{k}]' for k in range(nv)) + f"amix=inputs={nv}:normalize=0,apad,atrim=0:{total}[v]"]
        ins += ['-stream_loop', '-1', '-i', ep['music']]; mi = nv
    else:
        ins = ['-i', ep['voice'], '-stream_loop', '-1', '-i', ep['music']]; mi = 1
        fl = [f"[0:a]aresample=48000,volume=1.0,apad,atrim=0:{total}[v]"]
    ms = ep.get('music_start', 0)
    fl += [f"[{mi}:a]aresample=48000,atrim={ms}:{ms+total},asetpts=N/SR/TB,volume={ep.get('music_vol',0.35)},afade=t=in:d=1,afade=t=out:st={total-1.5}:d=1.5[m]",
           "[v]asplit=2[v1][vk]", "[m][vk]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md]"]
    mix = ['[v1]', '[md]']
    for k, (path, at, gain) in enumerate(ep.get('sfx', [])):
        ins += ['-i', path]
        fl.append(f"[{mi+1+k}:a]aresample=48000,volume={gain},adelay={int(at*1000)}:all=1[s{k}]")
        mix.append(f'[s{k}]')
    # voix plus claire et presente (EQ radio/cinema), puis mixage
    fl.append(''.join(mix) + f"amix=inputs={len(mix)}:normalize=0,atrim=0:{total},highpass=f=60,acompressor=threshold=-18dB:ratio=2.5:attack=15:release=200[a]")
    pre = os.path.join(tmp, 'pre.wav')
    run(['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-filter_complex', ';'.join(fl), '-map', '[a]', '-c:a', 'pcm_s24le', pre])
    # normalisation en 2 passes : exactement -14 LUFS (norme YouTube), pics a -1 dB
    meas = subprocess.run(['ffmpeg', '-hide_banner', '-i', pre, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                          capture_output=True, text=True).stderr
    m = json.loads(meas[meas.rindex('{'):meas.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    aud = os.path.join(tmp, 'a.m4a')
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', pre, '-af', ln + ',aresample=48000', '-c:a', 'aac', '-b:a', '320k', aud])
    # video enhancement + 4K upscale + captions
    vf = (f"fps={FPS},hqdn3d=1.2:1.2:3:3,scale=2160:3840:flags=lanczos,cas=0.55,"
          "eq=contrast=1.05:saturation=1.08:gamma=0.98,"
          "colorbalance=rs=-0.03:bs=0.04:rh=0.03:bh=-0.02,"      # etalonnage cinema : ombres bleutees, hautes lumieres chaudes
          "curves=master='0/0.02 0.25/0.22 0.75/0.79 1/0.98',deband,"  # courbe filmique douce
          "noise=c0s=5:c0f=t+u,"                                 # grain pellicule fin (evite les aplats et le banding)
          f"vignette=PI/7,subtitles={ass}:fontsdir={FONT_DIR}")
    out = ep['out']
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-i', aud, '-vf', vf, '-map', '0:v', '-map', '1:a',
         '-c:v', 'libx264', '-preset', ep.get('preset', 'medium'), '-crf', str(ep.get('crf', 18)), '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-x264-params', 'aq-mode=3',
         '-r', str(FPS), '-c:a', 'copy', '-movflags', '+faststart', '-shortest', out])
    print('OK', out)


if __name__ == '__main__':
    main(sys.argv[1])
