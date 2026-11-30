import json,re,subprocess
secs=json.load(open('secs.json'))
def sents(t): return [s for s in re.split(r'(?<=[\.\?\!…])\s+',t) if s.strip()]
def sil(f):
    o=subprocess.run(['ffmpeg','-i',f,'-af','silencedetect=noise=-35dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d\.]+)',o)]; en=[float(x) for x in re.findall(r'silence_end: ([\d\.]+)',o)]
    return list(zip(st,en))
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
T={};D={};SENT={}
for k,x in enumerate(secs):
    S=sents(x['text']); SENT[k]=S; f=f'el/s{k}.mp3'; d=dur(f); D[k]=round(d,2)
    sl=sil(f); ends=[e for s,e in sl]
    L=[len(s) for s in S]; tot=sum(L); t=[0.0]; c=0
    used=set()
    for i in range(1,len(S)):
        c+=L[i-1]; exp=0.15+ c/tot*(d-0.5)
        cand=[e for e in ends if abs(e-exp)<2.5 and e>t[-1]+0.6 and e not in used]
        if cand: b=min(cand,key=lambda e:abs(e-exp)); used.add(b); t.append(round(b-0.05,2))
        else: t.append(round(exp,2))
    T[k]=t
json.dump({'T':T,'D':D,'SENT':SENT},open('timing.json','w'),ensure_ascii=False)
for k in T: print(k,len(SENT[k]),D[k],T[k])
