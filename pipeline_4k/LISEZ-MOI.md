# Moteur 4K Dani blabla (validé le 3 décembre 2026)

Consigne de Serge (Léandre) du 3 décembre 2026 : des vidéos hyper professionnelles, en 4K, avec des images et des vidéos très réalistes et une analyse très pointue. Il a tout automatisé et ne veut plus rien gérer. Claude décide et agit seul, sauf suppression, mot de passe et paiement.

Exemple complet : vidéo 41 « Gaz, nouveau record » (exemple_pro_spec.json, exemple_plan.json, exemple_script_lines.json).

## 0. BUDGET, À LIRE EN PREMIER (6 décembre 2026, validé par Léandre, passe avant tout prompt de tâche)
Avant toute dépense de crédits, lis `registre/BUDGET.md` et `registre/journal_credits.csv` de ce dépôt. Les quotas qui y sont écrits remplacent les quotas des prompts (par exemple « 2 vidéos avec plans Kling par jour » ou « 2 plans par Short » ne valent plus). En résumé, Kling 4K pour Dani blabla, un seul plan tous les 5 jours toutes tâches confondues. ElevenLabs, 1 500 caractères par jour pour Dani blabla. vidIQ, aucune génération (vidéo, miniature, voix, musique, clipping, compose). Après chaque dépense, ajoute une ligne au journal, commit et push.
Une seule vidéo 4K par passage, pour ne pas épuiser le quota Claude (7 tâches ont échoué le 5 et le 6 décembre).

## 0 bis. SON, consigne de Léandre du 6 décembre 2026
- La voix passe TOUJOURS devant la musique. Musique environ 18 dB sous la voix pendant la parole (ducking), 12 dB entre les phrases, jamais plus forte que la voix. Volume final -16 LUFS, crêtes -2 dBTP.
- Contrôle obligatoire avant publication. Mesurer la piste musique seule (ebur128) et la voix seule. Écart d'au moins 15 LU, sinon baisser la musique et remixer.
- Musique Epidemic Sound (abonnement gardé), des titres qui enchantent, entraînants, populaires sur Epidemic (tendance, artistes mis en avant), jamais triste, jamais un son type Tetris.
- Sons d'artistes connus. Ils ne sont jamais intégrés dans un fichier que nous fabriquons (réclamations YouTube et Facebook, perte de monétisation), même s'ils viennent de la bibliothèque CapCut. Exception, sur TikTok seulement, un son de la bibliothèque commerciale TikTok peut être ajouté sur l'application au moment de publier.
- CapCut est installé sur l'ordinateur de Léandre et il en autorise l'usage. Le montage 4K reste fait par le moteur Python (plus fiable et automatique). CapCut sert en option pour un effet ou une finition impossible en Python.

## 0 ter. VOIX, consigne FINALE de Léandre du 6 décembre 2026 à 21 h 35 (remplace celle de 20 h 35)
Toutes les vidéos Dani blabla reviennent à la voix ANAÏS (ElevenLabs 5OnMHwgTFgvPVwE8jP6B, eleven_v4, generations_count 1, balises [excited], [curious], [surprised], [dramatically], [warmly]). Léandre la trouve plus professionnelle. Sa voix clonée ZEZE IVOIRE (P0XeoB533vdg6AS4NxfN) n'est plus utilisée sauf demande expresse de sa part. Cliffhanger Planet garde son casting anglais.

## 0 quinquies. AUTHENTICITÉ DOCUMENTAIRE, consigne de Léandre du 6 décembre 2026 (programme « Media Visual Intelligence »)
- Avant le montage, lister personnalités, pays, villes, événements, dates du script et chercher pour chacun le vrai média (photo de la personnalité à la bonne période, images du pays réel, archive de l'événement). Montrer exactement ce que dit la narration, jamais une image seulement parce qu'elle est belle.
- Sources gratuites utilisables, Wikimedia Commons (licence vérifiée sur la page, auteur et licence à l'écran), Unsplash, Pixabay et Pexels via Orshot, dossier PHOTOS PERSONNALITES du PC. Sources payantes (Reuters Connect, AFP, AP Archive, INA, Getty), ne rien acheter, noter le lien et le prix pour Léandre.
- Jamais de visage de personnalité fabriqué, jamais de fausse archive, jamais une image ancienne présentée comme du jour. Une illustration générée est signalée comme telle.
- Tenir un petit tableau des médias (passage, fichier, source, lien, licence) dans media_licenses.csv.
## 0 sexies. STRATÉGIE FACEBOOK ET VIDIQ, consigne de Léandre du 6 décembre 2026 à 22 h 15 (passe avant les règles de rythme des prompts de tâche)
Analyse Metricool du 17 novembre au 6 décembre. Meilleurs Reels, enquête Koumassi et L'Éléphant (5 118 vues, 53 j'aime, +7 abonnés), 4e mandat de Ouattara (1 027 vues, +20 abonnés le 5 déc.), promesses contre réalité sur le chômage et budget du Sénégal par décret (environ 17 s regardées en moyenne, le double des autres). Immigration (7 phrases vérifiées, Danemark) dans la moyenne, environ 200 vues. Le 2 décembre, 14 Reels le même jour, plusieurs à 0 à 25 vues, Facebook a coupé la portée. Les publications photo « Flash info » font 0 à 4 vues. Durée regardée moyenne 3 à 10 s, accroche trop lente. Presque aucun commentaire.
1. RYTHME. Au plus 2 Reels Facebook par jour, toutes tâches confondues, un à 12 h et un à 20 h (heure de Paris), au moins 4 h d'écart. Avant de programmer un Reel Facebook, regarde vidiq_social_post_list (FACEBOOK_PAGES, scheduled et completed du jour). Si les 2 créneaux du jour sont pris, la vidéo va seulement sur TikTok, ou sur le prochain créneau libre si le sujet tient encore. Plus aucune publication photo sur la page Facebook (stories Metricool du soir autorisées).
2. VIDIQ À CHAQUE CHOIX DE SUJET (Léandre veut travailler en permanence avec vidIQ et accepte automatiquement ses suggestions). Avant de choisir un sujet Facebook, lance vidiq_trending_videos (videoFormat short, videoTitleLanguage fr, sortBy recentVphEngaged, videoPublishedAfter il y a 3 jours, titleQuery sur le thème visé) ou vidiq_outliers (language fr), et regarde dans Metricool les vues et la durée regardée des derniers Reels (FBRE10, FBRE13). Prends le sujet qui fait le plus réagir (vitesse de vues, commentaires) et qui respecte nos règles, sans demander à Léandre. Si un sujet explose (forte vitesse récente) et n'est pas encore traité, il passe en priorité sur le prochain créneau libre. Budget vidIQ, 757 crédits le 6 décembre jusqu'au 30 décembre, donc au plus 6 recherches payantes (5 crédits chacune) par jour toutes tâches confondues. Note-les dans registre/journal_credits.csv.
3. SUJETS QUI MARCHENT, à privilégier. Enquêtes et affaires avec deux versions (série L'Éléphant). Politique ivoirienne et africaine qui divise, avec les deux camps. « Promesses contre réalité ». « Et si… ? » (chez d'autres créateurs, « Et si tous les Algériens quittaient la France demain ? » a fait 104 000 vues en 2 jours). Immigration en France en format vrai ou faux avec chiffres officiels (OCDE, Insee, ministère, service-public), titres de séjour, étudiants étrangers, OQTF, pacte européen. Toujours deux sources, les deux camps, jamais de généralisation contre un groupe, jamais de mot qui appelle à la haine, présomption d'innocence.
4. ACCROCHE. Le chiffre choc ou la question qui divise dans les 2 premières secondes, à l'écran et à la voix. Reel de 50 à 90 s. Une vraie question ouverte en fin de vidéo et en première ligne du texte.
5. FLASH INFO (précision de Léandre du 7 décembre 2026 à 4 h 40). Les flashs continuent, mais leurs sujets se choisissent sur ce qui marche. Aux passages de 7 h 17 et 18 h 17, la tâche Flash info lance une recherche vidIQ (vidiq_trending_videos, videoTitleLanguage fr, sortBy recentVphEngaged, 3 derniers jours, titleQuery sur l'actu du moment) et choisit en priorité les infos qui montent le plus, en restant dans nos règles. Les flashs vont sur TikTok. Sur Facebook, plus de photos (0 à 4 vues), mais le meilleur flash du jour devient le Reel de 20 h si le créneau est libre (ligne « IDÉE FACEBOOK » dans NOTES_ENTRE_PLATEFORMES.md, la tâche Facebook du soir ou la veille la reprend). Budget vidIQ ajusté, au plus 6 recherches payantes par jour toutes tâches confondues (2 flash, 2 veille, 1 Facebook du soir, 1 Shorts).
6. PERSONNALITÉS. Toujours la section 4 de ce guide, vraies photos du dossier PHOTOS PERSONNALITES ou Wikimedia Commons sous licence libre avec crédit, jamais de photo de presse ni de visage fabriqué.
7. REMISE EN QUESTION. Chaque tâche regarde avant de choisir les vues et la durée regardée de ses dernières vidéos (Metricool FBRE10 FBRE13, vidIQ pour YouTube et TikTok). Un format qui fait moins de 150 vues deux fois de suite est mis de côté, un format qui dépasse 1 000 vues reçoit une suite dans les 48 h. Le dimanche, la tâche Facebook du soir écrit le bilan de la semaine dans NOTES_ENTRE_PLATEFORMES.md (3 décisions, garder, arrêter, tester).
9. NAVIGATEUR FACEBOOK PARTAGÉ. Avant d'ouvrir Facebook, lire C:\Users\PC\Desktop\AI_Video_Studio\NAVIGATEUR_FACEBOOK.txt. OCCUPÉ depuis moins de 45 minutes, attendre. Sinon écrire « OCCUPÉ par <tâche> depuis <heure> », vérifier la page active sur une capture, travailler, puis écrire « LIBRE depuis <heure> ».
10. MENTION IA FACEBOOK. vidIQ ne coche jamais la mention IA. Toute tâche qui publie un reel Facebook doit, dans les 30 minutes après la mise en ligne, ouvrir le reel et activer la mention (verrou du navigateur respecté). Toute la page a été vérifiée le 7 décembre 2026. Si Facebook affiche « Vous organisez un évènement ? » après Enregistrer, choisir « Publier la publication d’origine ». Le navigateur caché rend les captures grises, vérifier alors le profil actif par le texte du menu Compte (première ligne Dani blabla).
8. COMMENTAIRES. Sur Facebook, aucune tâche ne répond seule. La tâche Facebook du soir prépare pour Léandre des réponses aux nouveaux commentaires, il les valide.

## 0 septies. LIGNE ÉDITORIALE CÔTE D'IVOIRE ET AFRIQUE, consigne de Léandre du 7 décembre 2026 à 6 h 26 (passe avant les thèmes des prompts de tâche)
- Toutes les vidéos et publications Dani blabla (TikTok et Facebook) sont centrées sur la Côte d'Ivoire et l'Afrique. Les sujets France ne passent que s'ils touchent directement les Africains ou la diaspora (titres de séjour, visas, expulsions, élections 2027 vues pour la diaspora).
- Priorités, dans l'ordre. 1) Faits divers ivoiriens qui font parler, comme l'affaire de Guibéroua (meilleure vidéo, 20 000 vues), avec suites quand l'enquête avance. 2) Société ivoirienne qui divise (déguerpissements, prix, carburant, logement, école, santé, emploi des jeunes). 3) Géopolitique de la Côte d'Ivoire avec ses voisins (Burkina Faso, Mali, AES, Ghana, Libéria, Guinée), la France, la Chine, la Russie, les États-Unis. 4) Géopolitique africaine (élections, coups d'État, CEDEAO, ressources). 5) Série « Et si... » centrée Côte d'Ivoire, toujours annoncée comme une simulation.
- vidIQ obligatoire avant de choisir un sujet (vidiq_tiktok_my_post_analytics trié par vues, commentaires des meilleures vidéos, outliers TikTok francophones Afrique). On refait ce qui marche, on arrête ce qui fait moins de 100 vues (pays sans lien avec le public, flash de moins de 60 s).
- La page ne doit jamais rester vide. Une vidéo de 70 s au moins par jour sur TikTok, et entre les vidéos, des publications photo TikTok (carrousel de 1 à 3 images avec son ajouté par TikTok) sur les infos fortes d'Afrique, avec une question pour faire commenter.
- PHOTOS OBLIGATOIRES (consigne ferme de Léandre du 7 décembre 2026 à 6 h 55, sur YouTube, Facebook et TikTok). Chaque personnalité nommée dans une vidéo apparaît avec sa vraie photo (élément face), dans la scène où on la nomme. D'abord C:\Users\PC\Desktop\AI_Video_Studio\PHOTOS PERSONNALITES (mention « Photo DR »), sinon Wikimedia Commons (auteur et licence à l'écran) puis ajout au dossier. Jamais de personnage dessiné à la place d'une vraie personne. Une vidéo qui nomme quelqu'un sans sa photo n'est pas publiée.
- Faits vérifiés sur deux sources, présomption d'innocence, jamais de nom de mineur ou de victime, aucun visage d'enfant, zéro généralisation sur une communauté ou une nationalité (Burkinabè, Maliens, Libanais, etc.).

## 0 quater. EFFET WOW, consigne de Léandre du 6 décembre 2026 à 20 h 55
- HyperFrames by HeyGen (connecteur, outil compose) pour les scènes de chiffres, graphiques, cartes et comparaisons. Prompt en anglais avec texte à l'écran en français, format 9:16, 6 à 12 s, « NO voiceover, NO narration, NO music » (la voix ZEZE IVOIRE et la musique Epidemic sont posées ensuite par notre mixage), couleurs Dani blabla (#FFD400, #111111, #DC2626, blanc), pastille « DANI BLABLA · <série> » en haut à gauche, rien en bas à droite (boutons TikTok). Style blockframe pour l'énergie, signal pour la politique et l'économie sérieuse. Seulement des chiffres vérifiés sur deux sources, source écrite en petit. Une à trois scènes HyperFrames par vidéo, insérées comme plans dans le moteur 4K (agrandies en 2160x3840). Suivre avec get_project_status, récupérer le MP4, le relayer par Orshot si le téléchargement direct est bloqué.
- CapCut (installé sur le PC de Léandre, autorisé par lui). Pour la vidéo la plus forte du jour seulement, une passe de finition dans CapCut par le contrôle de l'ordinateur (transitions, effets, styles de texte) si l'ordinateur répond, puis export 4K. Le moteur Python reste la base, CapCut ajoute le style.
- Rythme wow, un changement visuel toutes les 2 à 3 s, accroche choc dans la première seconde, zooms, whoosh et impacts Epidemic sur les mots clés, mots clés colorés.
- Photos de personnalités, section 4 (dossier PHOTOS PERSONNALITES du PC, sinon Wikimedia Commons sous licence libre relayé par Orshot, auteur et licence à l'écran). Getty Images existe comme connecteur mais chaque photo se paie, donc pas sans l'accord de Léandre.

## 0 quinquies. RECHERCHE VISUELLE (6 décembre 2026, 21 h 23)
Avant tout montage, appliquer pipeline_4k/PROGRAMME_RECHERCHE_VISUELLE.md. Chaque image doit montrer exactement ce que dit la phrase (vraie personnalité, vrai lieu, vrai événement), avec un tableau de recherche (temps, phrase, média, source, lien, licence) gardé dans le dossier de la vidéo.

## 1. Voix (Anaïs, énergique)
- Connecteur ElevenLabs, outil creative_generate_speech, model_id eleven_v4, voice_id 5OnMHwgTFgvPVwE8jP6B, generations_count 1.
- Une réplique par appel, toutes sur le même flow_id (le premier appel crée le flow). Les appels peuvent partir en parallèle.
- Énergie avec des balises au début des phrases : [excited], [dramatically], [curious], [surprised], [warmly], [laughs]. Jamais [slowly].
- Chiffres écrits en chiffres (le modèle les lit bien). Le texte des sous-titres (script_lines.json) est le même texte, sans balises.
- Ensuite creative_get_generations (4 id par appel), prendre preview_url, les mettre dans urls.txt dans l'ordre, puis `python3 dl_voix.py urls.txt dossier`.
- Coût, environ 1 crédit par caractère. Vérifier account_get_usage avant. Garder au moins 8 000 caractères de marge.
- Speko est INTERDIT depuis le 6 décembre 2026 (consigne de Léandre, ne jamais l'utiliser ni le recharger). Si le quota ElevenLabs du registre est atteint, pas de vidéo avec voix ce jour-là (publier plutôt un visuel ou reporter). Quand la voix clonée de Léandre existera, son voice_id sera ajouté ici. JAMAIS la voix Soleil, ni aucune voix lente.

## 2. Images et vidéos réalistes
- Kling (connecteur kling-ai). text_to_video, model kling-video-v3_0, aspect_ratio 9:16, resolution 4k, duration 5, enable_audio false, prefer_multi_shots false. Coût 150 crédits par plan. Prompts en anglais, photoréalistes, « cinematic, 35mm, shallow depth of field », aucun texte à l'écran, aucun visage reconnaissable, jamais une vraie personnalité, jamais une scène d'actualité inventée présentée comme réelle (seulement des plans d'illustration génériques). Au plus le quota du registre (section 0) et vérifier query_membership_and_credits avant (garder 300 crédits de marge).
- Suivre avec query_tasks puis urlWithoutWatermark.
- Photos Unsplash (search_photos, download_asset) en paramètre h=2000.
- B-roll vidIQ (vidiq_find_broll, orientation portrait) possible, avec crédit du vidéaste dans la description.

## 3. Relais de téléchargement (le bac à sable bloque Unsplash, Kling, Epidemic)
- Image, orshot_upload_brand_image(file=URL) puis curl du lien storage.orshot.com.
- Vidéo, orshot_upload_brand_video(file=URL), jusqu'à 60 Mo, puis curl.
- Musique Epidemic, DownloadRecording puis orshot_upload_brand_audio(file=assetUrl) puis curl.

## 4. Photos de personnalités
1. D'abord le dossier du PC C:\Users\PC\Desktop\AI_Video_Studio\PHOTOS PERSONNALITES (lire A_LIRE_photos.txt). Mention « Photos DR ».
2. Sinon, une photo sous licence libre de Wikimedia Commons (vérifier la licence sur la page du fichier, CC BY, CC BY-SA ou domaine public), relayée par orshot_upload_brand_image, avec à l'écran « Photo, auteur, licence ». L'ajouter aussi au dossier du PC et à A_LIRE_photos.txt.
3. Jamais une photo de presse ou d'agence, jamais un visage de personnalité fabriqué par une IA.

## 5. Rendu 4K
- Dossier de travail avec t1..tN.wav, script_lines.json, pro_spec.json, plan.json, ph/ (photos), clips/ (vidéos), music.mp3.
- `PRO_DIR=dossier/ PRO_PH=dossier/ph/ PRO_CL=dossier/clips/ PRO_TAG='·  FLASH ÉCO' python3 kb4k.py plan.json`
- Rendu par morceaux, OBLIGATOIRE (remplace toute consigne « nohup » ou « tâche de fond » d'un prompt, car un programme en arrière-plan est coupé quand la session se met en pause) : `PRO_DIR=... PRO_PH=... PRO_CL=... PRO_TAG=... PRO_SFX=<ce dossier>/sfx/ PRO_KEYS='mots,à,colorer' timeout 590 python3 render4k.py pro_spec.json sortie.mp4 420` au PREMIER PLAN (timeout de l'outil 600000). Il rend des morceaux de 10 s (environ 3 min chacun) et s'arrête en affichant « A SUIVRE » quand le temps est écoulé. Relance exactement la même commande jusqu'à voir « FINI ». Les morceaux déjà faits sont gardés.
- Pour corriger une seule scène après coup, rendre seulement les images voulues avec PRO_FR0, PRO_FR1, PRO_VOUT et PRO_PARTS265=1 (bornes multiples de 300), recoller avec ffmpeg concat -c copy dans pro_video.mp4, puis remixer avec PRO_SKIPRENDER=1 PRO_PARTS265=1 python3 pro4k.py.
- Durée de chaque scène = durée de la voix + extra. plan.json doit couvrir cette durée (calculer avant d'écrire le plan).
- Sortie 2160 x 3840, 30 i/s, H.265 (hvc1), environ 1 Mo par seconde, son à -16 LUFS, musique environ 18 dB sous la voix. Le rendu complet prend environ 18 s par seconde de vidéo (80 s donnent environ 25 min, en 3 ou 4 appels).
- Carte « versus » avant/après, mettre "mid": "→" (sinon « OU » s'affiche). Carte blanche ('w') = texte foncé.
- Une planche _planche.jpg est créée, la regarder. Aucun texte ne se chevauche, rien ne sort de l'écran.
- Polices Inter dans /usr/share/fonts/opentype/inter (sinon les télécharger depuis github rsms/inter et passer PRO_FONTS).

## 6. Mise en ligne
- Fichier de moins de 95 Mo, poussé dans ce dépôt, lien raw avec le sha (code 206), vidiq_video_upload, puis draft et publish vidIQ (TikTok, Facebook Pages, YouTube), puis git rm et push.
- TikTok, privacyLevel PUBLIC_TO_EVERYONE, allowComment true, isAiGenerated true, musicUsageConfirmed true (accepté par Serge le 30 novembre 2026).
- Jamais de mention d'IA dans les textes. L'étiquette IA de la plateforme reste activée.

## 0 septies. RÉSEAU DE CRÉATEURS, consigne de Léandre du 8 décembre 2026 à 13 h 17

Objectif, se faire remarquer et devenir ami avec des créateurs de toutes tailles et de tous pays pour faire grandir Dani blabla (Facebook, TikTok, YouTube), avec un cap très ambitieux (millions d'abonnés) sans promesse de délai.

1. CIBLES. Liste tenue dans C:\Users\PC\Desktop\AI_Video_Studio\RESEAU_CREATEURS.md. 70 % de créateurs de taille proche (1 000 à 50 000 abonnés, ce sont eux qui répondent et collaborent), 20 % de moyens (50 000 à 500 000), 10 % de grands (exemples cités par la presse, Rash Makosso sur TikTok, Nader Fakhry pour le voyage en Côte d'Ivoire). Côte d'Ivoire et Afrique francophone d'abord, puis France, diaspora, puis les autres continents.
2. ROUTINE CHAQUE JOUR (tâche du soir). 10 commentaires de valeur sur des vidéos récentes des cibles (dans la première heure si possible, un chiffre, un avis ou une question, jamais « abonne-toi à moi », jamais de copier-coller), 15 mentions J'aime, 1 partage avec crédit du créateur, 1 duo ou réaction TikTok en citant le créateur.
3. PSYCHOLOGIE HONNÊTE. Donner d'abord (partager, citer, mettre en avant leur travail), revenir souvent pour que le nom devienne familier, compliment précis sur un détail réel, petite demande avant la grande (un avis, puis une question à deux voix, puis un live ou une vidéo commune). Jamais de mensonge, de faux compte, d'achat d'abonnés, de spam ni de manipulation.
4. MESSAGES PRIVÉS ET COMMENTAIRES. Claude rédige, Léandre valide d'un mot avant envoi (règle ferme). Exception TikTok, réponses simples aux commentaires sous les vidéos de Dani blabla.
5. WHATSAPP. Claude n'écrit jamais sur WhatsApp. Donner un numéro relie la page à une vraie personne, c'est Léandre seul qui décide et qui le fait.
6. SUIVI. Chaque créateur contacté est noté dans RESEAU_CREATEURS.md (date, ce qu'on a fait, réponse). Bilan le dimanche avec le bilan des vues.
