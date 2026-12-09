import json
tl=json.load(open('/home/claude/attal/timeline.json'))
names=['Introduction']+[s['spec']['label'].replace('’',"'") for s in tl if s['kind']=='chapter']
starts=[0.0]+[s['start'] for s in tl if s['kind']=='chapter']
def mmss(t): t=int(t); return f'{t//60}:{t%60:02d}'
ch='\n'.join(f'{mmss(t)} {n.capitalize() if n.isupper() else n}' for t,n in zip(starts,names))
ch=ch.replace("L'état","L'État").replace("L'europe","L'Europe").replace("L'école","L'école").replace('Qui est-il ?','Qui est-il ?')
TITLE="Et si Gabriel Attal gagnait en 2027 ? Ses 5 ans en accéléré"
D=f"""Et si Gabriel Attal était élu président en 2027 ? Fin de la CSG sur les revenus du travail pour gagner jusqu'à 270 € nets de plus par mois, 1 000 € placés pour chaque bébé, brevet obligatoire pour entrer au lycée, États-Unis d'Europe. En face, 150 milliards d'économies, dont les deux tiers sur les dépenses sociales, une année blanche pour les aides et 100 000 postes de fonctionnaires de l'État en moins. On met son programme du 2 décembre 2026 en accéléré, on regarde qui y gagne et qui y perd, et on écoute les deux camps. Un sondage ne prédit pas le résultat. Aucune consigne de vote, juste des faits sourcés.

Et toi, jusqu'à 270 € de plus contre une année blanche pour les aides, tu signes ou pas ? Dis-le en commentaire, avec respect.

Chapitres
{ch}

Sources
1. LCP, présentation du programme et primaire, 2 décembre 2026 https://lcp.fr/actualites/jusqu-a-noel-pour-decider-gabriel-attal-fixe-une-echeance-pour-la-primaire-et-donne
2. Parlons Politique, ce que le programme Attal changerait, 2 décembre 2026 https://www.parlons-politique.fr/elections/salaire-net-en-hausse-depenses-sociales-sous-pression-ce-que-le-programme-attal-pourrait-changer-pour-les-francais_32365/
3. Livret « Prenons un temps d'avance », les 20 mesures principales, 2 décembre 2026 https://freedom.fr/wp-content/uploads/2026/12/Conference-de-presse-2-decembre.pdf
4. La Gazette France (AFP), Attal veut donner « un temps d'avance » à la France, 2 décembre 2026 https://www.lagazettefrance.fr/article/presidentielle-2027-les-dilemmes-de-gabriel-attal
5. Toute l'Europe, l'Europe dans le programme de Gabriel Attal, 3 décembre 2026 https://www.touteleurope.eu/vie-politique-des-etats-membres/programmes-de-la-presidentielle-2027-l-europe-souveraine-dans-le-programme-de-gabriel-attal/
6. Public Sénat, 100 000 postes de fonctionnaires et règle d'or, 3 juillet 2026 https://www.publicsenat.fr/actualites/politique/reduction-de-nombre-de-fonctionnaires-le-virage-a-180-degres-de-gabriel-attal
7. Econostrum, 100 000 fonctionnaires en moins et année blanche, 3 juillet 2026 https://econostrum.info/100-000-fonctionnaires-en-moins-2037/
8. Le Tribunal du Net, déficit zéro en 2037, 3 juillet 2026 https://www.letribunaldunet.fr/politique/gabriel-attal-mesures-choc-deficit-zero-2037.html
9. Orange Actu (AFP), les premières lignes du programme, 23 mai 2026 https://actu.orange.fr/politique/presidentielle-2027-gabriel-attal-revele-les-premieres-lignes-de-son-programme-magic-CNT000002pzsbo.html
10. MonVote2027, fiche de Gabriel Attal https://monvote2027.fr/candidat/attal
11. Public Sénat, sondage présidentielle, Marine Le Pen en tête https://www.publicsenat.fr/actualites/politique/sondage-presidentielle-2027-un-second-tour-le-pen-melenchon-assure-la-droite-et-le-bloc-central-peine-a-remonter-lisnard-confirme-sa-percee
12. Le Temps, Marine Le Pen favorite https://www.letemps.ch/en/world/france/despite-antisemitic-remarks-and-david-lisnard-marine-le-pen-is-a-stronger-favourite-than-ever-and-the-rn-more-confident-than-ever
13. Wikipedia, Gabriel Attal, Premier ministre de janvier à septembre 2024 https://en.wikipedia.org/wiki/Gabriel_Attal

Images libres de droits Pixabay. Musique FreePD (domaine public).

#Présidentielle2027 #GabrielAttal #EtSi"""
TAGS=["Gabriel Attal","présidentielle 2027","Et si","Renaissance","programme Attal","fin de la CSG","année blanche","fonctionnaires","1000 euros à la naissance","brevet obligatoire","États-Unis d'Europe","sondage présidentielle 2027","primaire droite et centre","élection présidentielle","actualité"]
open('/home/claude/attal/description.txt','w').write('TITRE\n'+TITLE+'\n\nDESCRIPTION\n'+D+'\n\nTAGS\n'+', '.join(TAGS)+'\n')
json.dump(dict(title=TITLE,text=D,tags=TAGS),open('/home/claude/attal/post.json','w'),ensure_ascii=False)
print(ch); print(len(D))
