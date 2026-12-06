# Style « analyse pro » Dani blabla (version cloud)

Utilisé quand le moteur du PC (Desktop\AI_Video_Studio\studio_libre\theme_analyse_pro) n'est pas accessible.
Modèle visuel : vidéo 37 Danemark (fichier danemark.mp4 dans l'historique git de ce dépôt).

## Chaîne de production (validée par Serge le 30 nov. 2026)
1. Voix : ZEZE IVOIRE (voix clonée de Léandre) (ElevenLabs P0XeoB533vdg6AS4NxfN, eleven_v4) en priorité. Si plus de crédits ElevenLabs,
   Manon via Speko (Cartesia 2f8e82c4-cb94-4e6d-8b6a-29bf58ceb60a, sonic-3.5, fr-FR), une seule génération,
   répliques séparées par <break time="1.5s"/>. Le wav arrive dans tool-results (ext.py sinon).
2. Photos : Unsplash search_photos -> download_asset -> orshot_upload_brand_image -> curl storage.orshot.com
   (images.unsplash.com est bloqué depuis le bac à sable).
3. Musique : Epidemic Sound DownloadRecording -> orshot_upload_brand_audio -> curl.
4. Rendu : `python3 pro_render.py spec.json dossier` (dossier avec voix.wav, p1.jpg..., music.mp3).
   Découpe la voix par silences (une scène par réplique), pauses ramenées à 0,45 s, rendu 1080x1920 30 i/s.
5. Mix : voix +12 dB, musique ~18 dB sous la voix, loudnorm I=-14, puis x264 crf 20 maxrate 7M.
6. Contrôle : planche d'images de chaque scène (aucun texte qui se chevauche ou sort de l'écran).
7. Programmation Metricool via lien raw de ce dépôt, fichier retiré du dépôt juste après.

Carrousel 4 images : carrousel.py (même charte).
