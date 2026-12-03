"""Studio Pro - fabrique des prompts photo-realistes pour Kling (image et video).

But : des personnages inventes qui ressemblent a de vraies personnes filmees
(peau, lumiere, optique), sans effet plastique ni rendu 3D.
Jamais le nom ni le visage d'une vraie personnalite : pour elles, on utilise
de vraies photos, pas des images generees.

  python prompts_real.py "a young airport worker with a flashlight" --scene "empty terminal at night" --lumiere nuit --format v
"""
import argparse, json

CAMERAS = {
    'doc':     'documentary photograph, shot on Sony A7 IV, 35mm lens at f/2, natural available light',
    'cinema':  'cinematic film still, ARRI Alexa 35, 50mm anamorphic lens, shallow depth of field, subtle film grain',
    'portrait': 'editorial portrait, Canon R5, 85mm lens at f/1.8, soft key light, catchlights in the eyes',
    'rue':     'candid street photography, Fujifilm X100V, 23mm, eye level, natural motion',
}
LUMIERES = {
    'jour': 'soft overcast daylight, gentle shadows',
    'or': 'golden hour sunlight, warm rim light, long soft shadows',
    'nuit': 'night scene, practical lights only, cold fluorescent fill and warm tungsten accents, deep but readable shadows',
    'alarme': 'flashing red emergency light, hard shadows, smoke in the air',
    'lampe': 'single flashlight beam as key light, dust particles visible in the beam',
    'interieur': 'warm interior lighting from lamps and windows, natural bounce light',
}
PEAU = ('realistic skin texture with visible pores and fine imperfections, natural skin tones, '
        'individual hair strands, accurate hands with five fingers, natural asymmetry, real fabric texture')
NEGATIF = ('cartoon, anime, illustration, 3d render, CGI, plastic skin, airbrushed, waxy, oversmoothed, doll face, '
           'uncanny, extra fingers, deformed hands, fused fingers, distorted eyes, text, watermark, logo, signature, '
           'oversaturated, HDR halo, blurry face, duplicate person, celebrity likeness')
FORMATS = {'v': '9:16', 'h': '16:9', 'carre': '1:1'}


def build(sujet, scene='', camera='cinema', lumiere='jour', action='', fmt='v', video=False):
    parts = [f'Photorealistic {CAMERAS[camera]}.', f'{sujet}', f'{action}' if action else '', f'Setting: {scene}.' if scene else '',
             f'Lighting: {LUMIERES[lumiere]}.', PEAU + '.', 'Looks like a real photograph of real people, not generated.']
    if video:
        parts.append('Natural human motion, subtle breathing and blinking, handheld camera with slight sway, '
                     'motion consistent with real physics, no morphing, face stays identical throughout.')
    p = ' '.join(x for x in parts if x)
    return {'prompt': p, 'negative_prompt': NEGATIF, 'aspect_ratio': FORMATS[fmt]}


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('sujet'); a.add_argument('--scene', default=''); a.add_argument('--action', default='')
    a.add_argument('--camera', default='cinema', choices=CAMERAS); a.add_argument('--lumiere', default='jour', choices=LUMIERES)
    a.add_argument('--format', default='v', choices=FORMATS); a.add_argument('--video', action='store_true')
    x = a.parse_args()
    print(json.dumps(build(x.sujet, x.scene, x.camera, x.lumiere, x.action, x.format, x.video), indent=1, ensure_ascii=False))
