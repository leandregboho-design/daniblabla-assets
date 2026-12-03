# Telecharge les repliques ElevenLabs (une URL preview_url par ligne dans urls.txt)
# et ecrit t1.wav ... tN.wav, silences du debut et de la fin retires.
# Usage : python3 dl_voix.py urls.txt dossier
import subprocess, sys, os
urls = [u.strip() for u in open(sys.argv[1]) if u.strip()]
d = sys.argv[2].rstrip('/') + '/'
for i, u in enumerate(urls, 1):
    mp3 = f'{d}v{i}.mp3'
    subprocess.run(['curl', '-s', '-o', mp3, u], check=True)
    af = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', mp3, '-af', af, '-ar', '44100', '-ac', '1', f'{d}t{i}.wav'], check=True)
    os.remove(mp3)
    print(f't{i}.wav ok')
