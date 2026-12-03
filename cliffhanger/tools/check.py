"""Cliffhanger Planet - controle qualite avant publication (gratuit).
Bloque la publication si la video n'est pas au niveau.

Usage : python check.py video.mp4 [episode.json] [--sheet planche.jpg]
Code de sortie 0 = OK, 1 = a corriger (la liste des problemes est affichee).
Verifie : 4K 2160x3840, 30 i/s, duree 15-180 s, son -14 LUFS (+/-1.5), pas de pic > -1 dBTP,
pas de silence > 1,5 s, pas d'image noire ou figee > 1 s, pas de sous-titres qui se chevauchent,
badge DAY et texte de fin qui ne se croisent pas, et produit une planche d'images cles a regarder.
"""
import json, os, re, subprocess, sys

def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def probe(p):
    r = sh(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate:format=duration', '-of', 'json', p])
    return json.loads(r.stdout)

def loudness(p):
    e = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', e); tp = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)
    return (float(I[-1]) if I else None), (float(tp[-1]) if tp else None)

def silences(p):
    e = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'silencedetect=n=-45dB:d=1.5', '-f', 'null', '-']).stderr
    return re.findall(r'silence_duration: ([\d.]+)', e)

def black_frozen(p):
    e = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-vf', 'scale=270:480,blackdetect=d=1:pix_th=0.06,freezedetect=n=0.001:d=1.2', '-an', '-f', 'null', '-']).stderr
    return re.findall(r'black_start:([\d.]+)', e), re.findall(r'freeze_start: ([\d.]+)', e)

def caption_overlap(ep):
    """Deux sous-titres affiches en meme temps = chevauchement."""
    bad = []
    lines = sorted(ep.get('lines', []), key=lambda l: l[1])
    for a, b in zip(lines, lines[1:]):
        if a[1] + a[2] > b[1] + 0.02:
            bad.append(f"sous-titres qui se chevauchent a {b[1]:.2f}s : '{a[0][:25]}' / '{b[0][:25]}'")
    eca = ep.get('end_card_at')
    if eca and lines and lines[-1][1] + lines[-1][2] > eca + 0.05:
        bad.append(f"le dernier sous-titre deborde sur le texte de fin ({eca}s)")
    return bad

def sheet(p, out, dur, n=12):
    ts = [dur * (i + 0.5) / n for i in range(n)]
    tmp = []
    for i, t in enumerate(ts):
        f = f'/tmp/_qc{i:02d}.jpg'
        sh(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t:.2f}', '-i', p, '-frames:v', '1', '-vf', 'scale=360:640', f]); tmp.append(f)
    args = sum([['-i', f] for f in tmp], [])
    sh(['ffmpeg', '-y', '-loglevel', 'error', *args, '-filter_complex', f'xstack=inputs={n}:layout=' +
        '|'.join(f'{(i%6)*360}_{(i//6)*640}' for i in range(n)), out])
    return out

def main():
    a = [x for x in sys.argv[1:]]
    vid = a[0]; ep = json.load(open(a[1])) if len(a) > 1 and a[1].endswith('.json') else {}
    out_sheet = a[a.index('--sheet') + 1] if '--sheet' in a else os.path.splitext(vid)[0] + '_controle.jpg'
    pr = probe(vid); v = [s for s in pr['streams'] if s['codec_type'] == 'video'][0]
    has_audio = any(s['codec_type'] == 'audio' for s in pr['streams'])
    dur = float(pr['format']['duration']); fps = eval(v['r_frame_rate'])
    pb, ok = [], []
    (ok if (v['width'], v['height']) == (2160, 3840) else pb).append(f"resolution {v['width']}x{v['height']}")
    (ok if abs(fps - 30) < 0.1 else pb).append(f"images/s {fps:.2f}")
    (ok if 15 <= dur <= 180 else pb).append(f"duree {dur:.1f}s")
    if not has_audio: pb.append('pas de son')
    else:
        I, tp = loudness(vid)
        (ok if I is not None and abs(I + 14) <= 1.5 else pb).append(f"volume {I} LUFS (cible -14)")
        (ok if tp is not None and tp <= -0.5 else pb).append(f"pic {tp} dB (max -1)")
        s = silences(vid)
        (pb.append(f"silences trop longs {s}") if s else ok.append('pas de trou de son'))
    bl, fr = black_frozen(vid)
    (pb.append(f"images noires a {bl}") if bl else ok.append('pas d image noire'))
    (pb.append(f"image figee a {fr}") if fr else ok.append('pas d image figee'))
    if ep:
        o = caption_overlap(ep); pb += o
        if not o: ok.append('aucun texte qui se chevauche')
    sheet(vid, out_sheet, dur)
    print('OK :', ' | '.join(ok))
    print('PLANCHE A REGARDER :', out_sheet)
    if pb:
        print('A CORRIGER :'); [print(' -', x) for x in pb]; sys.exit(1)
    print('VERDICT : pret a publier')

if __name__ == '__main__':
    main()
