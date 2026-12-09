# Build lines.json + v/vNN.wav from script.py and per-scene voice files vin/sNN.wav
import json, subprocess, os, sys
sys.path.insert(0,'/home/claude/attal'); from script import S, CH
NBS=' '
def nb(x):
    if isinstance(x,str):
        for a in ['100 000','1 000 €','150 Md€','270 €','34 ans','3 %','0 %']:
            x=x.replace(a,a.replace(' ',NBS))
        return x.replace(' ?',NBS+'?')
    if isinstance(x,(list,tuple)): return type(x)(nb(y) for y in x)
    if isinstance(x,dict): return {k:(v if k in('img','person') else nb(v)) for k,v in x.items()}
    return x
os.makedirs('v',exist_ok=True)
L=[];n=0;IMG={}
for k in range(13):
    if k in CH:
        n+=1; c=CH[k]
        subprocess.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i','anullsrc=r=48000:cl=mono','-t','1.8',f'v/v{n:02d}.wav'],check=True)
        L.append(('N','chapter','',{'cnum':c[0],'label':c[1],'kicker':'ET SI ATTAL GAGNAIT ?' if k!=12 else 'POUR FINIR','chip':('PARTIE '+c[0]+' SUR 11') if c[0]!='!' else 'À RETENIR'}))
        IMG[n]=[x for x in S if x[0]==k][0][3]['img']
    for j,(s,txt,kind,sp) in enumerate(S):
        if s!=k: continue
        n+=1
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'vin/s{j+1:02d}.wav','-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ac','1','-ar','48000',f'v/v{n:02d}.wav'],check=True)
        sp=dict(sp)
        if not os.path.exists('/home/claude/hf/attal/assets/img/p_attal.png'): sp.pop('person',None)
        L.append(('N',kind,txt,nb(sp))); IMG[n]=sp['img']
last=f'v/v{n:02d}.wav'
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',last,'-af','apad=pad_dur=3',last+'.p.wav'],check=True); os.replace(last+'.p.wav',last)
json.dump({'L':L,'IMG':IMG},open('lines.json','w'),ensure_ascii=False,indent=0)
print(len(L))
