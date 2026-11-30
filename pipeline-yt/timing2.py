import json,re,subprocess
secs=json.load(open('secs.json'))
def sents(t): return [s for s in re.split(r'(?<=[\.\?\!…])\s+',t) if s.strip()]
def sil(f):
    o=subprocess.run(['ffmpeg','-nostdin','-i',f,'-af','silencedetect=noise=-35dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d\.]+)',o)]; en=[float(x) for x in re.findall(r'silence_end: ([\d\.]+)',o)]
    return list(zip(st,en))
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
T={};D={};SENT={}
for k,x in enumerate(secs):
    S=sents(x['text']); SENT[k]=S; f=f'el/s{k}.mp3'; d=dur(f); D[k]=round(d,2)
    sl=sil(f); ends=[e for s,e in sl if s>0.2]
    # speech time excluding pauses
    L=[len(s)+8 for s in S]; tot=sum(L); t=[0.0]; c=0
    for i in range(1,len(S)):
        c+=L[i-1]; exp=0.2+c/tot*(d-0.6)
        cand=[e for e in ends if abs(e-exp)<1.6 and e>t[-1]+0.5]
        t.append(round(min(cand,key=lambda e:abs(e-exp))-0.05,2) if cand else round(max(exp,t[-1]+0.5),2))
    T[k]=t
json.dump({'T':T,'D':D,'SENT':SENT},open('timing.json','w'),ensure_ascii=False)
for k in T: print(k,D[k],T[k])
