"""Studio Pro - controle qualite automatique d'une video finie, avant publication.

Verifie : definition, images/s, debit, duree, son (volume EBU R128 et crete),
images noires, images figees, nettete, hautes lumieres brulees, noirs bouches.
Ecrit un rapport lisible et sort avec le code 1 si un point bloque.

  python sp_qc.py video.mp4 [--cible short|long]
"""
import sys, json, re, subprocess, argparse
import numpy as np, cv2


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main(path, cible='long'):
    j = json.loads(sh(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate,bit_rate:format=duration,bit_rate',
                       '-of', 'json', path]).stdout)
    v = [s for s in j['streams'] if s['codec_type'] == 'video'][0]
    has_a = any(s['codec_type'] == 'audio' for s in j['streams'])
    dur = float(j['format']['duration']); br = int(j['format'].get('bit_rate', 0)) / 1e6
    a, b = v['r_frame_rate'].split('/'); fps = float(a) / float(b)
    W, H = int(v['width']), int(v['height'])
    R = []; bloque = False

    def note(ok, txt, grave=True):
        nonlocal bloque
        R.append(('OK   ' if ok else ('BLOQUE ' if grave else 'A VOIR ')) + txt)
        if not ok and grave: bloque = True

    note(max(W, H) >= 3840, f'definition {W}x{H} (4K attendu)', grave=False)
    note(abs(fps - round(fps)) < 0.01 and fps >= 24, f'{fps:.2f} images/s')
    note(br >= 15, f'debit {br:.1f} Mbit/s (au moins 15 pour une 4K nette)', grave=False)
    if cible == 'short':
        note(dur <= 180, f'duree {dur:.1f} s (Short, 3 min max)')
    else:
        note(dur >= 480, f'duree {dur:.1f} s (8 min mini pour les pubs au milieu)', grave=False)
    if has_a:
        e = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
        I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); P = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1])
        tgt = -14 if cible == 'short' else -16
        note(abs(I - tgt) <= 1.5, f'volume {I:.1f} LUFS (cible {tgt})')
        note(P <= -0.9, f'crete {P:.1f} dBFS (rien au-dessus de -1)')
        sil = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'silencedetect=n=-45dB:d=1.5', '-f', 'null', '-']).stderr
        n = len(re.findall('silence_end', sil))
        note(n == 0, f'{n} blanc(s) de plus de 1,5 s dans le son', grave=False)
    else:
        note(False, 'pas de piste son')
    e = sh(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-vf', 'scale=480:-2,blackdetect=d=0.4:pix_th=0.06,freezedetect=n=0.002:d=2.5',
            '-an', '-f', 'null', '-']).stderr
    nb = len(re.findall('black_start', e)); nf = len(re.findall('freeze_start', e))
    note(nb == 0, f'{nb} passage(s) noir(s)', grave=False)
    note(nf == 0, f'{nf} image(s) figee(s) plus de 2,5 s', grave=False)
    # nettete et exposition sur 12 images reparties
    cap = cv2.VideoCapture(path); N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or int(dur * fps)
    sharp, burn, crush = [], [], []
    for k in range(12):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int((k + 0.5) * N / 12)); ok, f = cap.read()
        if not ok: continue
        g = cv2.cvtColor(cv2.resize(f, (1080, int(1080 * f.shape[0] / f.shape[1]))), cv2.COLOR_BGR2GRAY)
        sharp.append(cv2.Laplacian(g, cv2.CV_64F).var())
        burn.append((g >= 250).mean() * 100); crush.append((g <= 4).mean() * 100)
    s = float(np.median(sharp)) if sharp else 0
    note(s >= 60, f'nettete {s:.0f} (en dessous de 60 = image molle)', grave=False)
    note(max(burn or [0]) < 6, f'hautes lumieres brulees {max(burn or [0]):.1f} % max', grave=False)
    note(max(crush or [0]) < 12, f'noirs bouches {max(crush or [0]):.1f} % max', grave=False)
    print(f'Controle qualite de {path}'); print('\n'.join(R))
    print('RESULTAT', 'A CORRIGER' if bloque else 'PRET A PUBLIER')
    return 1 if bloque else 0


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('--cible', default='long', choices=['short', 'long'])
    a = p.parse_args(); sys.exit(main(a.src, a.cible))
