import json, subprocess, os
J = json.load(open('/home/claude/promesses/timing.json'))
T = {int(k): v for k, v in J['T'].items()}; D = {int(k): v for k, v in J['D'].items()}; SENT = {int(k): v for k, v in J['SENT'].items()}
CH = {2:('1','SARKOZY 2007'),3:('2','SARKOZY, LE BILAN'),4:('3','HOLLANDE 2012'),5:('4','HOLLANDE, LE BILAN'),6:('5','MACRON 2017'),7:('6','MACRON 1, LE BILAN'),8:('7','MACRON 2022'),9:('8','MACRON 2, OÙ EN EST-ON'),10:('9','LA DETTE'),11:('10','POURQUOI CES ÉCARTS'),12:('!','À RETENIR')}
S = [
(0,0,2,'title',{'kicker':'PROMESSES CONTRE RÉALITÉ','lines':['ILS AVAIENT PROMIS','VOICI LES CHIFFRES'],'sub':'Sarkozy, Hollande, Macron','img':'assemblee'}),
(0,2,4,'verdict',{'kicker':'UNE IDÉE D’ABONNÉ','word':'MERCI JABO','tone':'mid','sub':'Proposée en commentaire','img':'paris_night'}),
(0,4,7,'compare',{'kicker':'SON IDÉE','left':('AVANT L’ÉLECTION','ON CHIFFRE'),'right':('APRÈS','ON VÉRIFIE ?'),'plain':True,'img':'budget1'}),
(0,7,8,'list',{'kicker':'4 MANDATS','items':['Sarkozy 2007','Hollande 2012','Macron 2017 et 2022'],'img':'vote1'}),
(0,8,10,'verdict',{'kicker':'NOTRE RÈGLE','word':'NEUTRES','tone':'mid','sub':'Pas de consigne de vote, sources en description','img':'flag1'}),
(1,0,3,'list',{'kicker':'NOS 3 RÈGLES','items':['Des promesses avec un chiffre','La réalité selon l’Insee','Le contexte compte'],'img':'bureau'}),
(1,3,5,'list',{'kicker':'LES GRANDES CRISES','items':['Crise financière 2008','Covid','Flambée de l’énergie'],'img':'euros1'}),
(1,5,8,'title',{'kicker':'C’EST PARTI','lines':['ON COMMENCE','PAR 2007'],'sub':'Promesse, puis réalité','img':'paris_night'}),
(2,0,3,'title',{'kicker':'NICOLAS SARKOZY','lines':['TRAVAILLER PLUS','POUR GAGNER PLUS'],'sub':'Son slogan de 2007','person':'sarkozy','img':'usine'}),
(2,3,6,'counter',{'value':'5 %','label':'de chômage promis à la fin du mandat','stamp':'AVRIL 2007','person':'sarkozy','img':'bureau'}),
(2,6,8,'list',{'kicker':'AUSSI PROMIS','items':['Tenir les finances publiques','Heures sup défiscalisées'],'person':'sarkozy','img':'budget1'}),
(3,0,3,'bars',{'stamp':'CHÔMAGE, PROMIS CONTRE RÉEL','hi':'RÉEL 2012','bars':[('PROMIS',44,'5 %'),('RÉEL 2012',88,'≈ 10 %')],'person':'sarkozy','img':'bureau'}),
(3,3,6,'bars',{'stamp':'DETTE PUBLIQUE, EN % DU PIB','hi':'2012','bars':[('2007',71,'64 %'),('2012',100,'90 %')],'person':'sarkozy','img':'budget1'}),
(3,6,9,'verdict',{'kicker':'LE CONTEXTE','word':'CRISE 2008','tone':'mid','sub':'Chômage et dette en hausse partout','person':'sarkozy','img':'euros1'}),
(3,9,10,'compare',{'kicker':'VERDICT','left':('CHÔMAGE','NON TENU'),'right':('DETTE','NON TENU'),'plain':True,'person':'sarkozy','img':'assemblee'}),
(4,0,2,'title',{'kicker':'FRANÇOIS HOLLANDE','lines':['DES CHIFFRES','SUR LA TABLE'],'sub':'Élu en 2012','person':'hollande','img':'assemblee'}),
(4,2,4,'counter',{'value':'3 %','label':'de déficit promis dès 2013, l’équilibre en 2017','stamp':'DÉFICIT','person':'hollande','img':'budget1'}),
(4,4,5,'title',{'kicker':'AVANT FIN 2013','lines':['INVERSER LA COURBE','DU CHÔMAGE'],'sub':'Son deuxième engagement','person':'hollande','img':'bureau'}),
(4,5,6,'counter',{'value':'75 %','label':'de taxe sur les revenus de plus d’1 million d’euros','stamp':'MESURE SYMBOLE','person':'hollande','img':'euros1'}),
(5,0,3,'bars',{'stamp':'DÉFICIT 2013, PROMIS CONTRE RÉEL','hi':'RÉEL','bars':[('PROMIS',73,'3 %'),('RÉEL',100,'4,1 %')],'person':'hollande','img':'budget1'}),
(5,3,6,'compare',{'kicker':'LA COURBE DU CHÔMAGE','left':('PROMIS','FIN 2013'),'right':('RÉEL','2016'),'plain':True,'person':'hollande','img':'bureau'}),
(5,6,8,'list',{'kicker':'LA TAXE À 75 %','items':['Censurée','Payée par les entreprises','Abandonnée en 2015'],'person':'hollande','img':'euros1'}),
(5,8,9,'bars',{'stamp':'DETTE PUBLIQUE, EN % DU PIB','hi':'2017','bars':[('2012',93,'92 %'),('2017',100,'99 %')],'person':'hollande','img':'budget1'}),
(6,0,2,'title',{'kicker':'EMMANUEL MACRON','lines':['TROIS OBJECTIFS','PRÉCIS'],'sub':'Élu en 2017','person':'macron','img':'paris_night'}),
(6,2,5,'list',{'kicker':'SES PROMESSES','items':['Chômage à 7 % en 2022','120 000 fonctionnaires en moins','60 milliards d’économies'],'person':'macron','img':'bureau'}),
(6,5,7,'counter',{'value':'35 Md€','label':'d’économies bien documentées selon l’Institut Montaigne','stamp':'SUR 60 ANNONCÉS','person':'macron','img':'budget1'}),
(7,0,4,'bars',{'stamp':'CHÔMAGE','hi':'FIN 2021','bars':[('2017',100,'9,6 %'),('FIN 2021',77,'7,4 %'),('OBJECTIF',73,'7 %')],'person':'macron','img':'bureau'}),
(7,4,6,'verdict',{'kicker':'120 000 POSTES EN MOINS','word':'ABANDONNÉ','tone':'mid','sub':'Il y a même plus d’agents publics','person':'macron','img':'assemblee'}),
(7,6,8,'bars',{'stamp':'DETTE PUBLIQUE, EN % DU PIB','hi':'2022','bars':[('2017',89,'99 %'),('2022',100,'111 %')],'person':'macron','img':'budget1'}),
(8,0,2,'counter',{'value':'5 à 6 %','label':'de chômage, le plein emploi visé pour 2027','stamp':'RÉÉLU EN 2022','person':'macron','img':'bureau'}),
(8,2,4,'list',{'kicker':'AUSSI PROMIS','items':['Déficit sous 3 % en 2027','Retraite repoussée, d’abord à 65 ans'],'person':'macron','img':'retraite'}),
(8,4,6,'counter',{'value':'44,5 Md€','label':'par an, le coût du programme selon l’Institut Montaigne','stamp':'CHIFFRAGE','person':'macron','img':'budget1'}),
(9,0,3,'counter',{'value':'8,2 %','label':'de chômage au troisième trimestre 2026','stamp':'INSEE','person':'macron','img':'bureau'}),
(9,3,5,'bars',{'stamp':'DÉFICIT, EN % DU PIB','hi':'2024','bars':[('OBJECTIF 2027',52,'3 %'),('2024',100,'5,8 %'),('2025',88,'5,1 %')],'person':'macron','img':'budget1'}),
(9,5,8,'compare',{'kicker':'LA RETRAITE','left':('RÉFORME 2023','64 ANS'),'right':('DEPUIS 2026','GELÉE À 62 ANS 9 MOIS'),'plain':True,'person':'macron','img':'retraite'}),
(9,8,9,'verdict',{'kicker':'MANDAT EN COURS','word':'À SUIVRE','tone':'mid','sub':'Le bilan final reste à faire','person':'macron','img':'assemblee'}),
(10,0,1,'title',{'kicker':'UN SEUL CHIFFRE','lines':['LA DETTE','PUBLIQUE'],'sub':'Vingt ans en un coup d’œil','img':'budget1'}),
(10,1,6,'bars',{'stamp':'DETTE PUBLIQUE, EN % DU PIB','hi':'2026','bars':[('2007',54,'64 %'),('2012',76,'90 %'),('2017',83,'99 %'),('2022',93,'111 %'),('2026',100,'119 %')],'img':'budget1'}),
(10,6,8,'verdict',{'kicker':'DROITE, GAUCHE, CENTRE','word':'TOUJOURS PLUS','tone':'mid','sub':'La dette a augmenté à chaque mandat','img':'euros1'}),
(11,0,2,'title',{'kicker':'POURQUOI CES ÉCARTS','lines':['DEUX','LECTURES'],'sub':'On écoute les deux camps','img':'assemblee'}),
(11,2,5,'list',{'kicker':'POUR LEURS DÉFENSEURS','items':['Les crises ont tout bousculé','Sans argent public, ç’aurait été pire'],'img':'euros1'}),
(11,5,7,'list',{'kicker':'POUR LEURS CRITIQUES','items':['Des promesses trop belles','Des économies jamais faites'],'img':'budget1'}),
(11,7,9,'verdict',{'kicker':'À TOI DE JUGER','word':'TON AVIS','tone':'mid','sub':'Les deux lectures s’appuient sur des faits','img':'flag1'}),
(12,0,3,'list',{'kicker':'À RETENIR','items':['Aucun mandat n’a tout tenu','Le plus proche, 7 % en 2022','La dette monte à chaque fois'],'img':'assemblee'}),
(12,3,6,'title',{'kicker':'EN 2027','lines':['COMMENT VONT-ILS','LES TENIR ?'],'sub':'Pose-toi la question','img':'vote2'}),
(12,6,8,'title',{'kicker':'ET TOI ?','lines':['QUELLE PROMESSE','ON VÉRIFIE ?'],'sub':'Dis-le en commentaire. Merci Jabo','img':'vote1'}),
(12,8,10,'title',{'kicker':'DANI BLABLA','lines':['ABONNE-TOI','LA SÉRIE CONTINUE'],'sub':'Les sources sont dans la description','img':'paris_night'}),
]
NBS='\u00a0'
def nb(x):
    if isinstance(x,str): return x.replace('120 000','120'+NBS+'000').replace(' Md€',NBS+'Md€').replace('5 à 6','5'+NBS+'à'+NBS+'6').replace(' %',NBS+'%').replace(' €',NBS+'€').replace(' ?',NBS+'?')
    if isinstance(x,(list,tuple)): return type(x)(nb(y) for y in x)
    if isinstance(x,dict): return {k:(v if k=='img' else nb(v)) for k,v in x.items()}
    return x
S=[(a,b,c,d,nb(e)) for a,b,c,d,e in S]
N=13
for k in range(N):
    pos = 0
    for s,a,b,_,_ in [x for x in S if x[0]==k]: assert a==pos,(k,a,pos); pos=b
    assert pos==len(SENT[k]),(k,pos,len(SENT[k]))
os.makedirs('/home/claude/promesses/v', exist_ok=True)
L=[];n=0;IMG={}
for k in range(N):
    if k in CH:
        n+=1; c=CH[k]
        subprocess.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i','anullsrc=r=48000:cl=mono','-t','3.6',f'v/v{n:02d}.wav'])
        L.append(('N','chapter','',{'cnum':c[0],'label':c[1],'kicker':'PROMESSES CONTRE RÉALITÉ' if k!=12 else 'POUR FINIR','chip':('PARTIE '+c[0]+' SUR 10') if c[0]!='!' else 'À RETENIR'}))
        IMG[n]=[x for x in S if x[0]==k][0][4]['img']
    for s,a,b,kind,sp in [x for x in S if x[0]==k]:
        n+=1
        t0=max(0,T[k][a]-0.12); t1=(T[k][b]-0.12) if b<len(T[k]) else D[k]
        subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',f'{t0:.2f}','-to',f'{t1:.2f}','-i',f'/home/claude/promesses/el/s{k}.mp3','-ac','1','-ar','48000',f'v/v{n:02d}.wav'])
        L.append(('N',kind,' '.join(SENT[k][a:b]),sp)); IMG[n]=sp['img']
last=f'v/v{n:02d}.wav'
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',last,'-af','apad=pad_dur=10',last+'.p.wav']); os.replace(last+'.p.wav',last)
json.dump({'L':L,'IMG':IMG},open('lines.json','w'),ensure_ascii=False,indent=0)
print(len(L))
