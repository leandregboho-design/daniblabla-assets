# Rendu 4K par morceaux, relancable : chaque appel fait les morceaux manquants
# dans la limite de temps donnee, puis assemble quand tout est pret.
# Usage : PRO_DIR=... (autres PRO_*) python3 render4k.py pro_spec.json sortie.mp4 [secondes_max]
import os, sys, json, subprocess, time, glob
import soundfile as sf
spec_p, out = sys.argv[1], sys.argv[2]
budget = float(sys.argv[3]) if len(sys.argv) > 3 else 520
D = os.environ.get('PRO_DIR', './')
HERE = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(spec_p))
total = sum(sf.info(D + f't{i + 1}.wav').duration + sc.get('extra', 0.5) for i, sc in enumerate(spec['scenes']))
nfr = int(total * 30); CH = int(os.environ.get('PRO_CHUNK', 300))
env = dict(os.environ, PRO_PARTS265='1')
t0 = time.time()
parts = []
for k, a in enumerate(range(0, nfr, CH)):
    b = min(nfr, a + CH); p = f'{D}part_{k:03d}.mp4'; parts.append(p)
    if os.path.exists(p + '.ok'): continue
    if time.time() - t0 > budget: print('A SUIVRE', k, '/', (nfr + CH - 1) // CH); sys.exit(2)
    e = dict(env, PRO_FR0=str(a), PRO_FR1=str(b), PRO_VOUT=p)
    s = time.time()
    subprocess.run([sys.executable, HERE + '/pro4k.py', spec_p, out], env=e, check=True)
    open(p + '.ok', 'w').write('ok'); print('morceau', k, round(time.time() - s), 's')
lst = D + 'parts.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', D + 'pro_video.mp4'], check=True)
subprocess.run([sys.executable, HERE + '/pro4k.py', spec_p, out], env=dict(env, PRO_SKIPRENDER='1'), check=True)
for p in parts:
    os.remove(p); os.remove(p + '.ok')
print('FINI', out)
