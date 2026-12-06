# PRO4K, le moteur vidéo 4K de Dani blabla

Tout se fabrique gratuitement sur le processeur. Les seuls services utilisés sont la voix ElevenLabs (abonnement de Léandre), les photos Unsplash (passées par Orshot, car le bac à sable ne peut pas les télécharger directement) et la musique Epidemic Sound (passée par Orshot aussi).

## Ce que fait le moteur
1. Les photos réelles sont agrandies en 4K (2160 x 3840) par Real-ESRGAN `realesr-general-x4v3`, un modèle fait pour les photos. Il a été converti en ONNX sans PyTorch avec `pth2npz.py` puis `make_onnx.py`.
2. Un relief 3D est calculé avec MiDaS, puis la caméra avance, recule, glisse ou monte dans la photo (`motion` vaut push, pull, orbit ou rise).
3. L'image reçoit un étalonnage cinéma (courbe en S, ombres bleutées, hautes lumières chaudes), un vignettage, un assombrissement des zones de texte et un grain argentique léger.
4. Chaque scène s'ouvre sur une transition zoom et flash. Une barre de progression jaune reste en haut de l'écran.
5. Les textes sont dessinés en 4K (Inter Display Black, Inter Bold, Anton). Ils entrent avec une animation, et les chiffres défilent avec un compteur (`"count": true`).
6. Les sous-titres défilent mot à mot, le mot prononcé s'affiche en jaune.
7. Avant tout rendu, la mise en page est contrôlée. Aucun texte ne doit en toucher un autre ni sortir de la zone sûre des Reels. Sinon le moteur s'arrête et dit quoi corriger.
8. Pour le son, la voix et la musique passent par un ducking automatique, avec un réglage final à -16 LUFS et une crête à -1,5 dB.
9. Si le fichier dépasse 280 Mo, il est réencodé automatiquement. vidIQ accepte 299 Mo au maximum.

## Installation (nouvelle session)
```
pip install --break-system-packages onnx onnxruntime opencv-contrib-python-headless numpy pillow fonttools
curl -sL -o /tmp/rg.pth https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth
python3 pth2npz.py /tmp/rg.pth models/general.npz && python3 make_onnx.py
```
Le fichier `models/midas_small.onnx` se copie depuis cliffhanger/models (cp ../cliffhanger/models/midas_small.onnx models/). Le modèle photo realesr_general_x4.onnx est déjà dans pro4k/models.

## Fabriquer une vidéo
1. Écrire `spec.json` (exemple dans `exemple_spec.json`). Il faut une scène par réplique, avec `audio`, `bg` (photo ou vidéo), `say` (texte dit, qui sert aux sous-titres), puis au choix `kicker`, `big`, `count`, `sub`, `cards`, `verdict`, `source`, `credit`, `photo` et `person`.
2. Voix. Faire une réplique par appel `creative_generate_speech` (ZEZE IVOIRE (voix clonée de Léandre) P0XeoB533vdg6AS4NxfN, eleven_v4, generations_count 1, texte commençant par [energetic] ou [excited]), toutes sur un même flow_id. Récupérer ensuite le `preview_url` avec `creative_get_generations`. Le lien elevenlabsusercontent.com se télécharge directement avec curl. Couper les silences de début et de fin.
3. Photos. Faire `search_photos`, puis `download_asset`, puis `orshot_upload_brand_image` (file = l'URL), puis un curl du lien storage.orshot.com.
4. Musique. Faire `DownloadRecording`, puis `orshot_upload_brand_audio` (file = assetUrl), puis un curl du lien storage.orshot.com.
5. Lancer `python3 pro4k.py spec.json --apercu` pour obtenir une image par scène, et la regarder.
6. Lancer `python3 pro4k.py spec.json` pour le rendu complet (environ 1 minute de calcul par tranche de 5 secondes de vidéo, sur 2 cœurs).
7. Lancer `python3 check.py video.mp4` pour le contrôle final (résolution, 30 i/s, volume, silences, images noires ou figées), et regarder la planche.

## Photos de personnalités
Seulement celles du dossier `C:\Users\PC\Desktop\AI_Video_Studio\PHOTOS PERSONNALITES` du PC de Léandre. On ne télécharge jamais de photo de personnalité sur internet et on ne génère jamais de faux visage d'une vraie personne. S'il n'y a pas de photo, il suffit de mettre `"photo": "absent.jpg", "person": "Prénom Nom"`. Le moteur dessine alors un monogramme élégant avec les initiales.

## Hébergement pour vidIQ (fichier 4K de plus de 100 Mo)
Le fichier va dans une release GitHub du dépôt (limite de 2 Go) :
`gh release upload pro4k-tmp video.mp4 --repo leandregboho-design/daniblabla-assets --clobber`
Ensuite on fait `vidiq_video_upload` avec l'URL `https://github.com/leandregboho-design/daniblabla-assets/releases/download/pro4k-tmp/video.mp4`, puis on retire le fichier avec `gh release delete-asset`.
