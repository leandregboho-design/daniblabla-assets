# Et si Gabriel Attal gagnait la présidentielle 2027 ?  — scènes (section, texte, type, spec)
import json
CH = {1:('1','QUI EST-IL ?'),2:('2','LES SONDAGES'),3:('3','TON SALAIRE'),4:('4','LES COMPTES'),5:('5','L’ÉTAT'),
      6:('6','TES ENFANTS'),7:('7','L’ÉCOLE'),8:('8','IMMIGRATION'),9:('9','L’EUROPE'),10:('10','POUR OU CONTRE'),
      11:('11','UN AN APRÈS'),12:('!','À RETENIR')}
S = [
(0,"Bonjour à tous. Aujourd'hui, on regarde ce qui se passerait si Gabriel Attal gagnait la présidentielle de 2027.",'title',{'kicker':'PRÉSIDENTIELLE 2027','lines':['ET SI ATTAL','GAGNAIT ?'],'sub':'Ses 5 ans en accéléré','img':'paris_night','person':'attal'}),
(0,"Le 2 décembre, il a enfin présenté son programme. 74 propositions, avec un slogan, prenons un temps d'avance.",'counter',{'value':'74','label':'propositions présentées le 2 décembre','stamp':'SON PROGRAMME','img':'conference','person':'attal'}),
(0,"Au menu, la fin de la CSG sur ton salaire, 150 milliards d'euros d'économies, et 1 000 euros pour chaque bébé, dès la naissance.",'list',{'kicker':'SES PROMESSES CHOC','items':['Fin de la CSG sur ton salaire','150 milliards d’économies','1 000 € pour chaque bébé'],'img':'euros1'}),
(0,"Alors, qui y gagne, et qui y perd ? Comme pour les autres candidats de la série, on prend ses propositions, on les met en accéléré, et on écoute les deux camps.",'verdict',{'kicker':'LA QUESTION','word':'QUI Y GAGNE ?','tone':'mid','sub':'Et qui y perd','img':'assemblee'}),
(0,"Pas de consigne de vote ici, juste des faits. Et toutes les sources sont dans la description.",'verdict',{'kicker':'NOTRE RÈGLE','word':'NEUTRES','tone':'mid','sub':'Pas de consigne de vote, sources en description','img':'flag1'}),

(1,"D'abord, qui est-il ? Gabriel Attal est né en 1989. En 2024, il est devenu Premier ministre d'Emmanuel Macron, de janvier à septembre.",'title',{'kicker':'QUI EST-IL ?','lines':['ANCIEN','PREMIER MINISTRE'],'sub':'De janvier à septembre 2024','img':'matignon','person':'attal'}),
(1,"Il avait alors 34 ans. C'est le plus jeune Premier ministre de l'histoire de la Cinquième République.",'counter',{'value':'34 ans','label':'le plus jeune Premier ministre de la Ve République','stamp':'RECORD','img':'matignon','person':'attal'}),
(1,"Aujourd'hui, il dirige Renaissance, le parti fondé autour d'Emmanuel Macron. Et il s'est déclaré candidat en mai 2026.",'list',{'kicker':'AUJOURD’HUI','items':['Chef de Renaissance','Candidat depuis mai 2026','Son thème, ton salaire'],'img':'paris_night','person':'attal'}),
(1,"Son pari, c'est de parler d'abord de ce que tu touches à la fin du mois. Il l'a dit lui-même, sa priorité, ce sont les salaires.",'verdict',{'kicker':'SA PRIORITÉ','word':'LES SALAIRES','tone':'mid','sub':'Ce que tu touches à la fin du mois','img':'bureau','person':'attal'}),

(2,"Où en est-il dans les sondages ? Pour l'instant, c'est compliqué pour lui.",'title',{'kicker':'LES SONDAGES','lines':['UN DÉPART','DIFFICILE'],'sub':'Le baromètre de décembre','img':'vote1'}),
(2,"Dans le baromètre Ifop de décembre, dans l'hypothèse la moins favorable pour lui, il tourne autour de 3 % des intentions de vote.",'counter',{'value':'3 %','label':'d’intentions de vote dans l’hypothèse la moins favorable','stamp':'IFOP, DÉCEMBRE 2026','img':'vote2'}),
(2,"Dans son propre camp, David Lisnard et Édouard Philippe sont devant lui. Et Marine Le Pen reste en tête de la course.",'list',{'kicker':'DEVANT LUI','items':['David Lisnard','Édouard Philippe','Marine Le Pen, en tête'],'img':'vote1'}),
(2,"La droite et le centre partent divisés. Gabriel Attal veut décider d'ici Noël comment départager les candidats. Et sans primaire, il propose de tous les réunir en janvier.",'compare',{'kicker':'UNE PRIMAIRE ?','left':('D’ICI NOËL','LA MÉTHODE'),'right':('SANS PRIMAIRE','RÉUNION EN JANVIER'),'plain':True,'img':'assemblee'}),
(2,"Attention, un sondage, c'est une photo à un instant donné. Ça ne prédit pas le résultat. Mais imaginons quand même. Mai 2027, Gabriel Attal est élu. Que se passe-t-il ?",'title',{'kicker':'IMAGINONS','lines':['MAI 2027','ATTAL ÉLU'],'sub':'Que se passe-t-il ?','img':'paris_night'}),

(3,"Premier chantier, ton salaire. Il veut supprimer la CSG sur les revenus du travail.",'title',{'kicker':'TON SALAIRE','lines':['FIN DE','LA CSG'],'sub':'Sur les revenus du travail','img':'fichepaie'}),
(3,"La CSG, c'est cette ligne sur ta fiche de paie qui part financer la Sécurité sociale. Elle est retirée avant que tu touches ton salaire.",'verdict',{'kicker':'LA CSG, C’EST QUOI ?','word':'UNE LIGNE','tone':'mid','sub':'Prélevée sur ta fiche de paie','img':'fichepaie'}),
(3,"Résultat promis, jusqu'à 270 euros nets de plus par mois.",'counter',{'value':'270 €','label':'nets de plus par mois, au maximum','stamp':'PROMESSE','img':'euros1'}),
(3,"Mais attention au mot jusqu'à. Ce n'est pas la même hausse pour tout le monde, ça dépend de ton salaire.",'verdict',{'kicker':'ATTENTION','word':'JUSQU’À','tone':'mid','sub':'Pas la même hausse pour tout le monde','img':'euros1'}),
(3,"Il parle aussi d'un droit au brut. L'idée, réduire l'écart entre ton salaire brut et ce que tu touches vraiment sur ton compte.",'compare',{'kicker':'LE DROIT AU BRUT','left':('TON BRUT','SUR LE CONTRAT'),'right':('TON NET','SUR TON COMPTE'),'plain':True,'img':'fichepaie'}),

(4,"Mais qui paie ? Pour financer tout ça, et réduire la dette, il annonce 150 milliards d'euros d'économies sur le quinquennat.",'counter',{'value':'150 Md€','label':'d’économies annoncées sur le quinquennat','stamp':'LE PLAN','img':'budget1'}),
(4,"Et les deux tiers de ces économies porteraient sur les dépenses sociales.",'bars',{'stamp':'OÙ SERAIENT LES ÉCONOMIES','hi':'SOCIAL','bars':[('SOCIAL',100,'2/3'),('LE RESTE',50,'1/3')],'img':'budget1'}),
(4,"Dès son premier budget, il propose une année blanche. Les aides sociales ne seraient pas augmentées pendant un an, sauf les petites retraites.",'title',{'kicker':'PREMIER BUDGET','lines':['UNE ANNÉE','BLANCHE'],'sub':'Aides gelées un an, sauf petites retraites','img':'retraite'}),
(4,"Son objectif, repasser sous 3 % de déficit avant 2032, et arriver à zéro déficit en 2037.",'bars',{'stamp':'DÉFICIT PUBLIC, SON OBJECTIF','hi':'2037','bars':[('AVANT 2032',60,'SOUS 3 %'),('2037',12,'0 %')],'img':'budget1'}),

(5,"Deuxième chantier, l'État lui-même. Il propose 100 000 postes de fonctionnaires de l'État en moins.",'counter',{'value':'100 000','label':'postes de fonctionnaires de l’État en moins','stamp':'L’ÉTAT','img':'bureau'}),
(5,"Comment ? Par des départs volontaires, et des départs à la retraite qui ne seraient pas remplacés.",'list',{'kicker':'COMMENT ?','items':['Des départs volontaires','Des retraites non remplacées'],'img':'bureau'}),
(5,"Mais pas partout. L'Éducation nationale, les Armées, la Justice et l'Intérieur seraient épargnés.",'list',{'kicker':'ÉPARGNÉS','items':['Éducation nationale','Armées','Justice','Intérieur'],'img':'classe'}),
(5,"Il veut aussi une règle d'or, pour obliger l'État à tenir ses comptes. Et un ministre qui dépasse son budget pourrait perdre son poste.",'verdict',{'kicker':'DISCIPLINE','word':'RÈGLE D’OR','tone':'mid','sub':'Un ministre qui dérape pourrait partir','img':'assemblee'}),

(6,"Maintenant, ta famille. Pour chaque enfant qui naît, l'État placerait 1 000 euros dès la naissance.",'counter',{'value':'1 000 €','label':'placés par l’État pour chaque bébé','stamp':'À LA NAISSANCE','img':'bebe'}),
(6,"Il appelle ça un pilier de capitalisation. L'argent serait placé, et il grossirait avec le temps, pour préparer la retraite de l'enfant.",'title',{'kicker':'POUR SA RETRAITE','lines':['UN PILIER DE','CAPITALISATION'],'sub':'L’argent placé grossit avec le temps','img':'bebe'}),
(6,"Ce serait une part de capitalisation en plus du système actuel, où ce sont les actifs d'aujourd'hui qui paient les pensions des retraités.",'compare',{'kicker':'DEUX SYSTÈMES','left':('AUJOURD’HUI','LES ACTIFS PAIENT'),'right':('EN PLUS','UNE ÉPARGNE PLACÉE'),'plain':True,'img':'retraite'}),

(7,"Et l'école ? Il veut que les enfants apprennent à lire dès la maternelle.",'title',{'kicker':'L’ÉCOLE','lines':['LIRE DÈS LA','MATERNELLE'],'sub':'Le plus tôt possible','img':'classe'}),
(7,"Il veut aussi rendre le brevet obligatoire pour entrer au lycée. Sans brevet, pas de seconde.",'verdict',{'kicker':'POUR ENTRER AU LYCÉE','word':'BREVET OBLIGATOIRE','tone':'mid','sub':'Sans brevet, pas de seconde','img':'classe'}),
(7,"Est-ce que ça rend l'école plus exigeante, ou plus dure pour les élèves en difficulté ? C'est tout le débat.",'compare',{'kicker':'LE DÉBAT','left':('POUR LES UNS','PLUS EXIGEANT'),'right':('POUR LES AUTRES','PLUS DUR'),'plain':True,'img':'classe'}),

(8,"Sur l'immigration, il défend ce qu'il appelle la préférence travail.",'title',{'kicker':'IMMIGRATION','lines':['LA PRÉFÉRENCE','TRAVAIL'],'sub':'Son principe','img':'border'}),
(8,"Concrètement, la France fixerait des quotas, et ferait venir en priorité des gens pour les métiers qui manquent de bras.",'list',{'kicker':'CONCRÈTEMENT','items':['Des quotas fixés','Priorité au travail','Métiers qui manquent de bras'],'img':'usine'}),
(8,"Pour ses soutiens, c'est une immigration choisie, liée au travail. Pour ses opposants, le débat reste entier, entre ceux qui veulent aller plus loin, et ceux qui trouvent ça trop dur.",'compare',{'kicker':'DEUX LECTURES','left':('SES SOUTIENS','CHOISIE ET UTILE'),'right':('SES OPPOSANTS','PAS ASSEZ OU TROP'),'plain':True,'img':'border'}),

(9,"Et l'Europe ? Là, il voit très grand. Il parle d'États-Unis d'Europe.",'title',{'kicker':'L’EUROPE','lines':['LES ÉTATS-UNIS','D’EUROPE'],'sub':'Son grand projet','img':'europe'}),
(9,"Son idée, une seule économie européenne, sans barrières entre les pays, avec des pays volontaires qui avancent plus vite ensemble.",'list',{'kicker':'SON IDÉE','items':['Une seule économie','Sans barrières intérieures','Des pays volontaires devant'],'img':'europe'}),
(9,"Pour ses soutiens, c'est la seule façon de peser face aux États-Unis et à la Chine. Pour ses opposants, c'est donner encore plus de pouvoir à Bruxelles.",'compare',{'kicker':'DEUX LECTURES','left':('POUR','PESER FACE À LA CHINE'),'right':('CONTRE','TROP DE BRUXELLES'),'plain':True,'img':'europe'}),

(10,"Alors, pour ou contre ? Ses soutiens mettent en avant un salaire net en hausse, une école plus exigeante, et un vrai plan pour réduire la dette.",'list',{'kicker':'SES SOUTIENS','items':['Un salaire net en hausse','Une école plus exigeante','Un plan contre la dette'],'img':'paris_night'}),
(10,"Ses opposants, eux, parlent de rigueur. Les deux tiers des économies touchent les aides sociales, et le financement de la protection sociale n'est pas encore détaillé.",'list',{'kicker':'SES OPPOSANTS','items':['Un plan de rigueur','Les aides sociales touchées','Un financement pas détaillé'],'img':'budget1'}),
(10,"Et dans son camp, Édouard Philippe refuse toujours une primaire. Ce qui complique tout pour départager les candidats.",'compare',{'kicker':'DANS SON CAMP','left':('ATTAL','UN DÉPARTAGE'),'right':('PHILIPPE','PAS DE PRIMAIRE'),'plain':True,'img':'vote2'}),

(11,"Imaginons maintenant un an après. Tout dépendrait des élections législatives qui suivent la présidentielle.",'title',{'kicker':'UN AN APRÈS','lines':['TOUT DÉPEND','DES LÉGISLATIVES'],'sub':'Il lui faut une majorité','img':'assemblee'}),
(11,"Avec une majorité, il pourrait voter la fin de la CSG et l'année blanche dès son premier budget.",'compare',{'kicker':'À L’ASSEMBLÉE','left':('AVEC MAJORITÉ','ÇA VA VITE'),'right':('SANS MAJORITÉ','BLOQUÉ'),'plain':True,'img':'assemblee'}),
(11,"Sans majorité, l'Assemblée pourrait bloquer une grande partie du programme. Et pour les États-Unis d'Europe, il faudrait convaincre les autres pays. Ça ne se fait pas en cinq ans.",'verdict',{'kicker':'L’EUROPE','word':'DES ANNÉES','tone':'mid','sub':'Il faut l’accord des autres pays','img':'europe'}),

(12,"Alors, que retenir ? Gabriel Attal promet jusqu'à 270 euros de plus par mois avec la fin de la CSG, et 1 000 euros placés pour chaque bébé.",'list',{'kicker':'À RETENIR','items':['Jusqu’à 270 € de plus par mois','1 000 € pour chaque bébé','Brevet obligatoire pour le lycée'],'img':'euros1','person':'attal'}),
(12,"En échange, 150 milliards d'économies, une année blanche pour les aides, et 100 000 postes de fonctionnaires en moins.",'list',{'kicker':'EN ÉCHANGE','items':['150 milliards d’économies','Une année blanche','100 000 fonctionnaires en moins'],'img':'budget1','person':'attal'}),
(12,"Mais aujourd'hui, il est loin derrière dans les sondages, et la droite et le centre doivent encore se départager.",'compare',{'kicker':'SES POINTS FAIBLES','left':('SONDAGES','LOIN DERRIÈRE'),'right':('SON CAMP','DIVISÉ'),'plain':True,'img':'vote1'}),
(12,"C'est à toi de te faire ton avis. Dis-moi en commentaire, 270 euros de plus contre une année blanche pour les aides, tu signes ou pas ?",'title',{'kicker':'ET TOI ?','lines':['TU SIGNES','OU PAS ?'],'sub':'Dis-le en commentaire, avec respect','img':'flag1'}),
(12,"Toutes les sources sont dans la description. Et abonne-toi, on continue la série avec les autres candidats.",'title',{'kicker':'DANI BLABLA','lines':['ABONNE-TOI','LA SÉRIE CONTINUE'],'sub':'Les sources sont dans la description','img':'paris_night'}),
]
if __name__=='__main__':
    t=' '.join(x[1] for x in S)
    print(len(S),'scenes',len(t.split()),'mots',len(t),'car', 'colons', sum(x[1].count(':') for x in S))
    def walk(o):
        if isinstance(o,str): return o.count(':')
        if isinstance(o,(list,tuple)): return sum(walk(y) for y in o)
        if isinstance(o,dict): return sum(walk(v) for k,v in o.items() if k!='img')
        return 0
    print('colons onscreen', walk([x[3] for x in S]+list(CH.values())))
