# Registre central des abonnements et des crédits (Media Command Center)

À lire par CHAQUE tâche avant toute dépense de crédits. Mis à jour le 6 décembre 2026 au soir.
Règle de Léandre, les crédits doivent tenir au moins 30 jours, avec 20 % de réserve. Aucune dépense, aucun achat, aucun changement de forfait.

## Abonnements
| Outil | Formule | Prix | Renouvellement | Rôle |
|---|---|---|---|---|
| ElevenLabs | Creator | 22 $ par mois | le 23 du mois | Voix (ZEZE IVOIRE (voix clonée de Léandre) pour Dani blabla, casting anglais pour Cliffhanger) |
| Kling | Pro (SVIP) | 32,56 $ par mois | le 3 du mois | Plans réalistes, images Cliffhanger |
| vidIQ | Boost (2 000 crédits par mois) | 199 $ par an ou 39 $ par mois | le 30 du mois | Recherche, publication TikTok, Facebook, YouTube |
| Epidemic Sound | Creator | essai jusqu'au 22 déc., puis 17,99 € par mois | le 22 du mois | Musique et bruitages |
| Metricool | Gratuit | 0 | 20 publications par mois, remise à zéro le 1er | Stories Facebook seulement |
| Canva | Équipe Éducation | 0 | - | Visuels, miniatures |
| Unsplash, Wikimedia Commons, Python, FFmpeg, GitHub | Gratuit | 0 | - | Photos libres, montage 4K, hébergement temporaire |

## Quotas par tâche (jusqu'aux prochains renouvellements)
Kling (1 706 crédits le 6 déc., renouvellement le 3 janv.). Seuil d'arrêt, 340 crédits (réserve 20 %).
- Cliffhanger Planet, 25 crédits par jour au maximum (images Kling à 4 crédits, bibliothèque lib/ pour le reste, aucun plan animé sauf jour exceptionnel et alors 0 image neuve ce jour-là).
- Dani blabla, toutes tâches confondues (Veille, Shorts, Facebook, vidéo longue), UN plan Kling 4K (150 crédits) au plus tous les 5 jours. Avant d'en lancer un, lire journal_credits.csv. Sinon, photos Unsplash, Wikimedia, B-roll vidIQ gratuit et cartes animées du moteur 4K.

ElevenLabs (47 266 caractères le 6 déc., remise à zéro le 23 déc.). Seuil d'arrêt, 9 500 caractères (réserve 20 %).
- Cliffhanger Planet, 700 caractères par jour au maximum.
- Dani blabla, 1 500 caractères par jour au maximum toutes tâches confondues (environ une vidéo de 80 s). Priorité à la vidéo la plus forte du jour.
- Une seule prise par réplique. Au-delà du quota, pas de vidéo voix ce jour-là. Speko est interdit depuis le 6 décembre 2026.
- Après le 23 déc., relire account_get_usage et refaire le calcul (crédits restants x 0,8 / jours jusqu'au reset).

vidIQ (812 crédits le 6 déc., renouvellement le 30 déc.).
- INTERDIT, génération de vidéos IA, miniatures, voix, musique, clipping, compose (c'est là que 600 crédits sont partis le 3 déc.).
- Autorisé, publication (gratuite), recherche mots-clés et tendances, 15 crédits par jour au maximum toutes tâches confondues.

Claude (quota d'utilisation du compte). Le 5 et le 6 déc., 7 tâches ont échoué faute de quota. Les passages ont été réduits le 6 déc. au soir. Chaque passage doit rester court, une vidéo 4K au plus par passage, pas de recherche inutile.

## Journal
Chaque tâche ajoute une ligne à journal_credits.csv dès qu'elle dépense (date, heure, tache, outil, credits, objet), puis commit et push (git pull --rebase avant le push, réessayer une fois si refus).
