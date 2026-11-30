import json,subprocess,re,os
groups=json.load(open('groups.json'))
os.makedirs('v2',exist_ok=True)
out={}
for gi,g in enumerate(groups):
    f=f'g/g{gi}.wav'
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
    log=subprocess.run(['ffmpeg','-nostdin','-i',f,'-af','silencedetect=n=-40dB:d=1.0','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)]
    en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
    # keep internal silences only
    pairs=[(a,b) for a,b in zip(st,en) if b<dur-0.05]
    assert len(pairs)==len(g)-1,(gi,len(pairs),len(g))
    cuts=[0.0]+[ (a+b)/2 for a,b in pairs]+[dur]
    for k,idx in enumerate(g):
        a=max(0,cuts[k]); b=cuts[k+1]
        o=f'v2/v{idx:02d}.wav'
        subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-ss',str(a),'-to',str(b),'-i',f,'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ar','44100','-ac','1',o],check=True)
        out[idx]=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',o]))
json.dump(out,open('v2dur.json','w'))
print(out)
