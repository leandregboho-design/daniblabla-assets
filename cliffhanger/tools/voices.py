"""Only One In The Room - voix GRATUITES des personnages (Kokoro, open source, tourne sur l'ordinateur, aucun credit).
Sert quand ElevenLabs n'a plus assez de caracteres (ou pour economiser) : chaque personnage garde SA voix Kokoro.
Les balises d'emotion facon ElevenLabs ([nervous], [whispering]...) sont retirees et changent juste un peu la vitesse.

Installation (une fois) : pip install kokoro-onnx soundfile
  modeles : https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
            https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
            (a mettre dans ../models)
Usage : python voices.py lignes.json dossier_sortie
  lignes.json = [["Daniel", "[calm] Sure, Chad. Let's talk about culture."], ["Chad", "Uh... Daniel?"], ...]
  -> dossier_sortie/v01_Daniel.wav ... + duree de chaque replique (pour placer les voix dans l'episode json)
"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(HERE, '..', 'models')
CAST = os.path.join(HERE, '..', 'cast_ootr.json')

DEFAULT = {'Daniel': 'am_michael', 'Chad': 'am_adam', 'Tyler': 'am_puck', 'Receptionist': 'af_heart',
           'HR': 'af_sarah', 'Maya': 'af_nova', 'CEO': 'am_eric', 'Dad': 'am_onyx', 'Narrator': 'am_fenrir'}
SPEED = {'nervous': 1.08, 'excited': 1.1, 'overexcited': 1.12, 'panicked': 1.15, 'angry': 1.05,
         'calm': 0.95, 'slow': 0.88, 'sad': 0.9, 'hurt': 0.9, 'whispering': 0.92, 'tense': 0.95, 'bitter': 0.92}
_k = None


def kokoro():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(os.path.join(MODELS, 'kokoro-v1.0.onnx'), os.path.join(MODELS, 'voices-v1.0.bin'))
    return _k


def voice_for(name):
    try:
        c = json.load(open(CAST))['characters'].get(name, {})
        if c.get('kokoro_voice'): return c['kokoro_voice']
    except Exception:
        pass
    return DEFAULT.get(name, 'am_michael')


def say(name, text, out):
    import soundfile as sf
    tags = re.findall(r'\[([^\]]+)\]', text)
    clean = re.sub(r'\[[^\]]+\]', '', text).strip()
    sp = 1.0
    for t in tags:
        for w in re.split(r'[ ,]+', t.lower()):
            if w in SPEED: sp = SPEED[w]
    s, sr = kokoro().create(clean, voice=voice_for(name), speed=sp, lang='en-us')
    sf.write(out, s, sr)
    return len(s) / sr


if __name__ == '__main__':
    lines = json.load(open(sys.argv[1])); od = sys.argv[2]; os.makedirs(od, exist_ok=True)
    res = []
    for i, (name, text) in enumerate(lines, 1):
        p = os.path.join(od, f'v{i:02d}_{name}.wav')
        d = say(name, text, p); res.append([p, round(d, 2), name]); print(p, round(d, 2))
    json.dump(res, open(os.path.join(od, 'durees.json'), 'w'), indent=1)
