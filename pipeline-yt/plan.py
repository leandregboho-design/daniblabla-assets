import json, subprocess, os
J = json.load(open('/home/claude/philippe/timing.json'))
T = {int(k): v for k, v in J['T'].items()}; D = {int(k): v for k, v in J['D'].items()}; SENT = {int(k): v for k, v in J['SENT'].items()}
CH = {1:('1','QUI EST-IL ?'),2:('2','LES SONDAGES'),3:('3','TA RETRAITE'),4:('4','TON TRAVAIL'),5:('5','L’ÉTAT'),6:('6','TA FAMILLE'),7:('7','L’ÉCOLE'),8:('8','SÉCURITÉ'),9:('9','L’ÉNERGIE'),10:('10','POUR OU CONTRE'),11:('11','UN AN APRÈS'),12:('!','À RETENIR')}
S = [
(0,0,2,'title',{'kicker':'PRÉSIDENTIELLE 2027','lines':['ET SI PHILIPPE','GAGNAIT ?'],'sub':'Ses 5 ans en accéléré','img':'paris_night'}),
(0,2,4,'list',{'kicker':'SES PROMESSES CHOC','items':['Retraite à 65 ans','Fin des 35 heures','350 € par mois dès le 1er enfant'],'img':'havre'}),
(0,4,5,'verdict',{'kicker':'LA QUESTION','word':'QUI Y GAGNE ?','tone':'mid','sub':'Et qui y perd','img':'euros1'}),
(0,5,7,'title',{'kicker':'NOTRE MÉTHODE','lines':['SES PROPOSITIONS','EN ACCÉLÉRÉ'],'sub':'Et on écoute les deux camps','img':'assemblee'}),
(0,7,8,'verdict',{'kicker':'NOTRE RÈGLE','word':'NEUTRES','tone':'mid','sub':'Pas de consigne de vote, sources en description','img':'flag1'}),
(1,0,2,'title',{'kicker':'QUI EST-IL ?','lines':['ANCIEN','PREMIER MINISTRE'],'sub':'De 2017 à 2020, sous Emmanuel Macron','img':'assemblee'}),
(1,2,4,'list',{'kicker':'AUJOURD’HUI','items':['Maire du Havre, réélu en 2026','Chef du parti Horizons','Candidat de la droite et du centre'],'img':'havre'}),
(1,4,6,'list',{'kicker':'AUSSI CANDIDATS','items':['Gabriel Attal','David Lisnard','Bruno Retailleau'],'img':'vote1'}),
(1,6,7,'compare',{'kicker':'UNE PRIMAIRE ?','left':('SES RIVAUX','POUR'),'right':('LUI','CONTRE'),'plain':True,'img':'vote2'}),
(1,7,8,'counter',{'value':'18 nov.','label':'il présente le premier volume de son programme','stamp':'CONFÉRENCE DE PRESSE','img':'paris_night'}),
(2,0,2,'verdict',{'kicker':'PRINTEMPS 2026','word':'FAVORI','tone':'mid','sub':'Le mieux placé face au RN','img':'vote1'}),
(2,2,4,'counter',{'value':'3e','label':'place mi-novembre, selon plusieurs instituts','stamp':'EN RECUL','img':'vote2'}),
(2,4,5,'list',{'kicker':'DEVANT LUI','items':['Marine Le Pen, largement en tête','Jean-Luc Mélenchon, deuxième'],'img':'assemblee'}),
(2,5,8,'verdict',{'kicker':'ATTENTION','word':'UNE PHOTO','tone':'mid','sub':'Un sondage ne prédit pas le résultat','img':'vote2'}),
(2,8,11,'title',{'kicker':'IMAGINONS','lines':['MAI 2027','PHILIPPE ÉLU'],'sub':'Que se passe-t-il ?','img':'paris_night'}),
(3,0,2,'counter',{'value':'65 ans','label':'l’âge légal de départ, progressivement','stamp':'RETRAITE','img':'retraite'}),
(3,2,4,'counter',{'value':'45 ans','label':'de cotisation pour une retraite complète','stamp':'DURÉE','img':'retraite'}),
(3,4,5,'verdict',{'kicker':'EXEMPTÉS','word':'1 SUR 3','tone':'mid','sub':'Un tiers des salariés hors de la réforme','img':'usine'}),
(3,5,7,'compare',{'kicker':'DEUX LECTURES','left':('POUR LUI','SAUVER LE SYSTÈME'),'right':('SES ADVERSAIRES','2 ANS DE PLUS'),'plain':True,'img':'retraite'}),
(4,0,2,'title',{'kicker':'TON TRAVAIL','lines':['FIN DES','35 HEURES'],'sub':'Revenir sur la durée légale','img':'usine'}),
(4,2,4,'counter',{'value':'2 heures','label':'de plus par semaine, sans cotisations sociales','stamp':'HEURES SUP','img':'bureau'}),
(4,4,6,'counter',{'value':'12 mois','label':'d’indemnisation chômage maximum, sauf seniors','stamp':'CHÔMAGE','img':'euros1'}),
(4,6,8,'verdict',{'kicker':'SON IDÉE','word':'TRAVAILLER PLUS','tone':'mid','sub':'Et coûter moins cher à l’État','img':'usine'}),
(5,0,2,'title',{'kicker':'L’ÉTAT','lines':['MOINS DE','DÉPENSES'],'sub':'Sa priorité','img':'budget1'}),
(5,2,4,'counter',{'value':'250 000','label':'postes de fonctionnaires en moins en 5 ans','stamp':'1 DÉPART SUR 3 REMPLACÉ','img':'bureau'}),
(5,4,5,'verdict',{'kicker':'SON OUTIL','word':'L’IA','tone':'mid','sub':'Pour une partie du travail administratif','img':'bureau'}),
(5,5,7,'compare',{'kicker':'DEUX LECTURES','left':('POUR LUI','AUTANT AVEC MOINS'),'right':('SES OPPOSANTS','MOINS DE SERVICES'),'plain':True,'img':'budget1'}),
(6,0,2,'title',{'kicker':'TA FAMILLE','lines':['SA MESURE','LA PLUS POPULAIRE ?'],'sub':'Les allocations familiales','img':'bebe'}),
(6,2,3,'counter',{'value':'350 €','label':'par mois, dès le premier enfant','stamp':'ALLOCATION FAMILIALE','img':'bebe'}),
(6,3,4,'compare',{'kicker':'LES ALLOCATIONS','left':('AUJOURD’HUI','DÈS LE 2E ENFANT'),'right':('SON PROJET','DÈS LE 1ER'),'plain':True,'img':'bebe'}),
(6,4,5,'list',{'kicker':'CLASSES MOYENNES','items':['Moins d’impôt','Pendant 3 ans après une naissance'],'img':'bebe'}),
(6,5,6,'title',{'kicker':'MOINS DE 35 ANS','lines':['ZÉRO FRAIS','DE NOTAIRE'],'sub':'Pour un premier logement','img':'maison'}),
(7,0,2,'counter',{'value':'+20 %','label':'de salaire moyen pour les profs, sur 5 ans','stamp':'ÉCOLE','img':'classe'}),
(7,2,3,'verdict',{'kicker':'ÉTABLISSEMENTS','word':'AUTONOMIE','tone':'mid','sub':'Plus de liberté pour s’organiser','img':'classe'}),
(7,3,5,'title',{'kicker':'ÇA FAIT DÉBAT','lines':['UNE AMENDE POUR','CERTAINS PARENTS'],'sub':'Responsabilisation scolaire','img':'classe'}),
(8,0,2,'verdict',{'kicker':'IMMIGRATION LÉGALE','word':'DIVISÉE PAR 2','tone':'mid','sub':'Un programme clairement à droite','img':'border'}),
(8,2,3,'title',{'kicker':'JUSTICE','lines':['PEINES','PLANCHERS'],'sub':'Des peines minimales pour certains délits','img':'prison'}),
(8,3,4,'counter',{'value':'30 000','label':'places de prison en plus','stamp':'PROMESSE','img':'prison'}),
(8,4,5,'verdict',{'kicker':'DÉLINQUANTS CONDAMNÉS','word':'RSA SUSPENDU','tone':'mid','sub':'Automatiquement','img':'prison'}),
(9,0,2,'title',{'kicker':'L’ÉNERGIE','lines':['TOUT SUR LE','NUCLÉAIRE'],'sub':'Son pari pour l’électricité','img':'nucleaire'}),
(9,2,4,'compare',{'kicker':'NOUVEAUX RÉACTEURS','left':('DÉJÀ PRÉVU','6 + 8 EN OPTION'),'right':('SON PROJET','14 AU TOTAL'),'plain':True,'img':'nucleaire'}),
(9,4,5,'verdict',{'kicker':'SON BUT','word':'MOINS CHÈRE','tone':'mid','sub':'Une électricité française sans carbone','img':'nucleaire'}),
(9,5,7,'verdict',{'kicker':'ATTENTION','word':'DES ANNÉES','tone':'mid','sub':'Un réacteur est long à construire','img':'nucleaire'}),
(10,0,4,'list',{'kicker':'SES SOUTIENS','items':['Un projet sérieux et courageux','Massif, en rupture','Familles et profs aidés'],'img':'havre'}),
(10,4,5,'list',{'kicker':'SES OPPOSANTS','items':['L’effort pèse sur les salariés','Retraite à 65 ans','Chômage plus court'],'img':'usine'}),
(10,5,6,'title',{'kicker':'DANS SON CAMP','lines':['ET LA','PRIMAIRE ?'],'sub':'Ses concurrents la réclament','img':'vote1'}),
(11,0,2,'title',{'kicker':'UN AN APRÈS','lines':['TOUT DÉPEND','DES LÉGISLATIVES'],'sub':'Il lui faut une majorité','img':'assemblee'}),
(11,2,4,'compare',{'kicker':'À L’ASSEMBLÉE','left':('AVEC MAJORITÉ','ÇA VA VITE'),'right':('SANS MAJORITÉ','BLOQUÉ'),'plain':True,'img':'assemblee'}),
(11,4,6,'verdict',{'kicker':'UN PREMIER VOLUME','word':'À PRÉCISER','tone':'mid','sub':'D’autres propositions à venir','img':'paris_night'}),
(12,0,2,'list',{'kicker':'À RETENIR','items':['Retraite à 65 ans','Fin des 35 heures','250 000 fonctionnaires en moins'],'img':'havre'}),
(12,2,3,'list',{'kicker':'EN ÉCHANGE','items':['350 € dès le 1er enfant','Profs payés 20 % de plus'],'img':'bebe'}),
(12,3,4,'compare',{'kicker':'SES POINTS FAIBLES','left':('SONDAGES','EN RECUL'),'right':('SON CAMP','DIVISÉ'),'plain':True,'img':'vote1'}),
(12,4,6,'title',{'kicker':'ET TOI ?','lines':['TU SIGNES','OU PAS ?'],'sub':'Dis-le en commentaire, avec respect','img':'flag1'}),
(12,6,8,'title',{'kicker':'DANI BLABLA','lines':['ABONNE-TOI','LA SÉRIE CONTINUE'],'sub':'Les sources sont dans la description','img':'paris_night'}),
]
NBS='\u00a0'
def nb(x):
    if isinstance(x,str): return x.replace('250 000','250'+NBS+'000').replace('30 000','30'+NBS+'000').replace(' %',NBS+'%').replace(' €',NBS+'€').replace(' ?',NBS+'?')
    if isinstance(x,(list,tuple)): return type(x)(nb(y) for y in x)
    if isinstance(x,dict): return {k:(v if k=='img' else nb(v)) for k,v in x.items()}
    return x
S=[(a,b,c,d,nb(e)) for a,b,c,d,e in S]
N=13
for k in range(N):
    pos = 0
    for s,a,b,_,_ in [x for x in S if x[0]==k]: assert a==pos,(k,a,pos); pos=b
    assert pos==len(SENT[k]),(k,pos,len(SENT[k]))
os.makedirs('/home/claude/philippe/v', exist_ok=True)
L=[];n=0;IMG={}
for k in range(N):
    if k in CH:
        n+=1; c=CH[k]
        subprocess.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i','anullsrc=r=48000:cl=mono','-t','3.6',f'v/v{n:02d}.wav'])
        L.append(('N','chapter','',{'cnum':c[0],'label':c[1],'kicker':'ET SI PHILIPPE GAGNAIT ?' if k!=12 else 'POUR FINIR','chip':('PARTIE '+c[0]+' SUR 11') if c[0]!='!' else 'À RETENIR'}))
        IMG[n]=[x for x in S if x[0]==k][0][4]['img']
    for s,a,b,kind,sp in [x for x in S if x[0]==k]:
        n+=1
        t0=max(0,T[k][a]-0.12); t1=(T[k][b]-0.12) if b<len(T[k]) else D[k]
        subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',f'{t0:.2f}','-to',f'{t1:.2f}','-i',f'/home/claude/philippe/el/s{k}.mp3','-ac','1','-ar','48000',f'v/v{n:02d}.wav'])
        L.append(('N',kind,' '.join(SENT[k][a:b]),sp)); IMG[n]=sp['img']
last=f'v/v{n:02d}.wav'
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',last,'-af','apad=pad_dur=10',last+'.p.wav']); os.replace(last+'.p.wav',last)
json.dump({'L':L,'IMG':IMG},open('lines.json','w'),ensure_ascii=False,indent=0)
print(len(L))
