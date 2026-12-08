# Pipeline vidéo longue YouTube Dani blabla (style « Et si… »)

Copier ce dossier dans /home/claude/<projet>/ et le contenu de hf_assets dans /home/claude/hf/<projet>/ (police et gsap dans assets/).
Musique FreePD : git clone https://github.com/0lhi/freepd /home/claude/0lhi/freepd (Backbeat, Beat One, Advertime, jamais le mix « type Tetris »).

Étapes
1. secs.py (S = sections, la première commence par « Bonjour à tous. Aujourd'hui, on regarde… ») puis python3 secs.py.
2. Voix Anaïs (ElevenLabs 5OnMHwgTFgvPVwE8jP6B) pour toutes les vidéos Dani blabla. Le 6 déc. 2026 à 21 h 35, Serge est revenu à Anaïs, plus professionnelle, à la place de sa voix clonée « ZEZE IVOIRE » (P0XeoB533vdg6AS4NxfN), qui n'est plus la voix par défaut. RÈGLE FERME depuis le 30 nov. 2026, ne JAMAIS découper la voix d'une section avec des temps estimés (timing.py et timing2.py sont abandonnés, ils coupaient les phrases au milieu, Serge l'a entendu). Une génération par groupe de scènes, avec <break time="1.6s" /> entre chaque phrase de scène, puis split_breaks.py coupe au milieu de chaque grand silence. Le script vérifie que le nombre de silences = nombre de scènes - 1, sinon il s'arrête. Chaque scène a donc sa phrase complète dans v/vNN.wav.

3. Énergie et rythme de la voix (depuis le 3 déc. 2026). Serge a repris l'abonnement ElevenLabs Creator et laisse Claude juger selon le sujet. Voix Anaïs sur ElevenLabs directement, modèle eleven_v4, une seule prise par groupe. Mettre une consigne de ton au début de chaque groupe, par exemple [energetic, upbeat news presenter tone] pour l'actu, l'argent et la politique, ou [warm, serious, steady pace] pour les sujets graves (travail des enfants, drames). Jamais de voix lente. Blancs courts, LEAD 0.12 et TAIL 0.38 dans build.py, EXTRA de 0 à 0.35 s, cartes de chapitre de 1.3 s. Garder au moins 8 minutes en ajoutant du vrai contenu sourcé, jamais en ajoutant du silence. Les vidéos déjà en ligne ne sont pas refaites, sauf si Serge le demande. Speko n'est plus utilisé.
3. python3 split_breaks.py, puis copier v2/vNN.wav en 48 kHz mono dans v/, silences de 3.9 s pour les cartes chapitre, et python3 build.py (LEAD 0.3, TAIL 0.68 pour laisser respirer). Espaces insécables avant % ? et dans « ».
4. plan.py (CH = chapitres, S = scènes (section, phrase début, phrase fin, type, spec), N = nombre de sections, images dans img/ en 1920x1080), remplacer les chemins de projet, puis python3 plan.py et python3 build.py (sortie /home/claude/hf/<projet>).
5. Planches : npx --yes hyperframes@0.9.83 snapshot . --at <temps> -o snap --no-end, lire les contact-sheet, aucun texte qui se chevauche.
6. Rendu : chunks.sh <hfdir> <outdir>/chunks <durée> en tâche de fond (jamais nohup), concat, puis mixer2.run('timeline.json', plan, 'mix_yt.wav') et mux loudnorm I=-14.
7. Version < 100 Mo pour l'import (libx264 veryfast -b:v 1300k -maxrate 2200k -bufsize 4400k, aac 128k).
8. Miniature avec thumb3.py (sans deux-points), description avec chapitres et sources (modèle exemple-description.txt).
9. Import YouTube avec vidIQ (vidiq_video_upload url raw GitHub, vidiq_upload_image, vidiq_social_post_draft_create puis vidiq_social_post_publish, public + publishAt, catégorie 25), puis dans YouTube Studio (Chrome) cocher « Non conçue pour les enfants » et « Contenu modifié Oui », enregistrer. Retirer ensuite les fichiers du dépôt.

Mises à jour du 30 novembre 2026
- Musique. Epidemic Sound en priorité (DownloadRecording, ouvrir assetUrl dans Chrome, le fichier arrive dans Téléchargements, puis device_stage_files). mixer2.py contient une liste ALLOWED qui bloque tout autre fichier, ajoute-y les nouveaux morceaux Epidemic. Interdit à vie, 3 am West End et tout son électronique en arpèges aigus. Mixage mix(..., under=22, gap=15), mux final loudnorm I=-16 TP=-2.
- Voix. Uniquement ElevenLabs, voix Anaïs (5OnMHwgTFgvPVwE8jP6B) depuis le 6 déc. 2026 au soir. Speko n'est plus utilisé. Puis split_breaks.py (jamais timing2.py).
- Photos de personnalités. Dans plan.py ajoute 'person':'nom' au spec de la scène et crée hf/<projet>/assets/img/p_nom.png (carte blanche 456 px avec nom et « Photos DR » ou crédit Commons). build.py affiche la carte à droite (left 1374px, top 190px). Vérifier sur la planche qu'elle ne couvre aucun texte. Exemple complet dans plan_exemple_promesses.py.

## Qualité 4K (depuis le 3 déc. 2026)
Toute vidéo (Dani blabla et Cliffhanger Planet) passe par studio_pro avant publication. Images, sp_image.py (4K, look adapté au sujet). Plans fixes, sp_motion.py (relief). Clips Kling, sp_clip.py. Montage fini, sp_master.py (--cible long ou short), puis sp_qc.py. On ne publie pas si le contrôle dit A CORRIGER. Personnages inventés réalistes, prompts_real.py pour Kling. Jamais d'image générée qui imite une vraie personnalité. Pour elles, uniquement les photos que Serge dépose dans Videos\DaniBlabla\Photos personnalites (une fois par personne, réutilisées ensuite).

## Règles du système de production (6 déc. 2026, validées par Serge)
- Speko n'est plus utilisé, jamais rechargé. Toutes les voix passent par ElevenLabs. Le 6 déc. 2026 au soir, Serge a choisi de revenir à Anaïs pour toutes les vidéos (sa voix clonée « ZEZE IVOIRE » reste disponible mais n'est plus utilisée par défaut).
- Kling, 50 crédits par jour maximum, réserve de 20 % jusqu'au renouvellement du 3 janvier. Pas de Kling pour Dani blabla quand Studio Pro et de vraies images suffisent.
- vidIQ, environ 27 crédits par jour jusqu'au 30 déc. ElevenLabs, environ 2 200 caractères par jour jusqu'au 23 déc., partagés avec Cliffhanger Planet.
- Images de fond, banques gratuites en plus d'Unsplash, Pexels et Pixabay (licences commerciales gratuites), récupérées par téléchargement Chrome comme Unsplash.
- LinkedIn, on ne touche à rien. On peut seulement préparer des vidéos, photos et textes pour LinkedIn.
- Rien n'est publié sans l'accord explicite de Serge. Registre des abonnements tenu à jour à chaque session.

- Ancienne consigne pour la voix clonée ZEZE IVOIRE (plus utilisée par défaut depuis le retour à Anaïs le 6 déc. 2026 au soir, eleven_v4), à mettre au début de chaque groupe : [natural human delivery, his own natural Ivorian accent, professional, warm and respectful, smooth and fluid flow, varied intonation, no audible breathing, no long pauses, not reading a script]. Textes écrits comme on parle, tutoiement, sans expressions ivoiriennes forcées.

## Programme « Media Visual Intelligence » (consigne de Léandre du 6 déc. 2026, pour TOUS les projets vidéo)

À appliquer automatiquement, sans qu'il ait à le rappeler.
1. Lire tout le script avant le montage et lister personnalités, pays, villes, événements, organisations, entreprises, dates, lieux, objets et infrastructures.
2. Chercher les vrais médias qui correspondent exactement à la narration (personnalité réelle à la bonne époque, vraies archives, vraies images de l'actualité). Ordre des sources : Reuters Connect, AFP, AP Archive, INA, ECPAD, Getty (payants, donner lien et prix, ne rien acheter), puis Wikimedia Commons, Pexels, Pixabay, Unsplash, Internet Archive, Europeana, chaînes officielles. Recherches en français et en anglais, comparer plusieurs résultats.
3. Tableau obligatoire avant montage, Temps, Narration, Média, Source, Lien, Licence, Statut. Ne jamais inventer de lien.
4. Dossier projet 01_SCRIPT, 02_RESEARCH, 03_PERSONALITIES, 04_ARCHIVES, 05_CURRENT_NEWS, 06_PHOTOGRAPHS, 07_STOCK_FOOTAGE, 08_AI_GENERATED, 09_VOICE, 10_MUSIC, 11_EDITING, 12_FINAL_EXPORT, 13_LICENSES_AND_SOURCES, noms de fichiers explicites.
5. Droits, A licence OK, B licence à obtenir, C droits inconnus. B et C jamais dans la version publiée.
6. L'IA reste complémentaire (cartes, animations, concepts), jamais une fausse archive ni une fausse personnalité.
7. Contrôle qualité final, chaque image correspond à la phrase entendue, rien de trompeur, sources identifiées.
8. Aucun achat, abonnement ou publication sans l'accord de Léandre.
Exemple appliqué, projet « Fin de la 2G » (6 déc. 2026).

## Choix des sujets avec vidIQ (consigne de Léandre du 6 déc. 2026, 22 h 08)

Travailler en permanence avec vidIQ pour choisir les sujets (analyse de la chaîne, des commentaires, des vidéos regardées et de l'actualité). Les sujets qui sortent en pic sont acceptés directement, sans attendre son avis, et ce qui est urgent se fait tout de suite. La publication reste soumise à son accord. Prévenir avant de dépenser des crédits vidIQ.

## Cartes hyper réalistes et dynamiques (consigne de Léandre du 7 déc. 2026)
- Dès qu'une vidéo présente une carte (pays, région, ville, trajet, comparaison entre pays), elle doit être hyper réaliste et très dynamique, et donner envie de regarder.
- Outils à utiliser quand c'est utile : HyperFrames (HeyGen) pour animer la carte (zoom progressif, tracés qui se dessinent, pays qui s'allument, étiquettes qui arrivent en douceur), et Canva pour un fond de carte réaliste ou une mise en page soignée.
- Pas de carte plate et figée. Relief, ombres, lumière, mouvement de caméra, couleurs franches pour la zone dont on parle.
- Les règles habituelles restent valables, aucun texte qui se chevauche, pas de deux-points dans les textes à l'écran, vérification des images clés avant publication.
- Consigne valable pour toutes les conversations vidéo, sauf celle des bandes dessinées (Cliffhanger Planet).

## Réseau de créateurs (consigne de Léandre du 8 déc. 2026)
Objectif. Se faire remarquer par des créateurs de toutes tailles, surtout les grands (Côte d'Ivoire, Afrique, Amérique, tous les continents), devenir proches d'eux, obtenir des collaborations et faire grandir Dani blabla vers le million, puis bien au-delà. La chaîne doit aussi pouvoir parler de sujets, montrer des voyages et faire des directs.

Méthode, chaque semaine
1. Une liste de 30 créateurs cibles, en trois étages. 20 de taille proche (1 000 à 50 000 abonnés), qui répondent et collaborent vite. 8 moyens (50 000 à 500 000). 2 grands, qu'on suit sur la durée.
2. Donner avant de demander. Regarder vraiment leurs vidéos, laisser un commentaire précis et utile dans la première heure après leur publication (une idée, un chiffre, une question), partager, citer leur travail dans nos vidéos avec leur nom.
3. Être régulier. Les mêmes créateurs plusieurs fois par semaine, toujours sincère, jamais de copier-coller.
4. Premier message privé seulement après plusieurs échanges publics. Court, personnel, un compliment précis, une proposition concrète gagnant-gagnant (Short en duo, réaction croisée, live à deux, sujet commun Côte d'Ivoire).
5. Proposer des collaborations à valeur claire : live TikTok à deux, vidéo « deux regards » France et Côte d'Ivoire, invitation dans une vidéo, échange de mentions.
6. Suivre chaque contact dans un tableau (nom, plateforme, taille, dernier échange, prochaine action).

Règles fixes
- Jamais de spam, jamais de commentaires automatiques en masse, jamais de faux comptes, de faux likes ou de faux abonnés. Les plateformes sanctionnent et la réputation compte plus que tout.
- Aucune manipulation, aucun mensonge. On attire par la qualité, la générosité et la régularité.
- Les messages privés rédigés par Claude sont montrés à Léandre par lots avant envoi. Il valide d'un mot.
- WhatsApp reste hors du périmètre de Claude. Quand un créateur propose d'échanger les numéros, Léandre le fait lui-même.
- Rien n'est payé sans son accord.

## Réseau de créateurs (consigne de Léandre du 8 déc. 2026)
- Objectif, se faire remarquer et devenir ami avec des créateurs de toutes tailles, surtout les grands (Côte d'Ivoire, Afrique, France, Amérique, tous les continents), pour des collaborations et pour faire grandir la chaîne.
- Méthode, être utile avant de demander. Commentaires sincères et précis dans la première heure de leurs vidéos, partages et mentions, Shorts de réaction qui les citent avec leur vraie photo, puis message privé court avec une idée de collaboration concrète.
- Échelle, chaque semaine 5 créateurs du même niveau (collabs rapides), 5 un cran au-dessus, 2 très gros comptes (visibilité).
- Messages et commentaires, rédigés au nom de Léandre, honnêtes, jamais de faux compliments génériques ni de copier-coller. Il valide chaque lot en un mot avant l'envoi. WhatsApp reste à lui seul.
- Jamais de spam, d'achat d'abonnés, de likes ou de vues, ni de follow/unfollow en masse (risque de blocage et de démonétisation).
- Langues, chaque créateur est contacté dans sa propre langue, y compris les langues rares (consigne du 8 déc. 2026). Pour une langue rare, un court mot en français ou en anglais suit le texte pour éviter tout contresens.
