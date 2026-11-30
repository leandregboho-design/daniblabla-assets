import json, numpy as np, sys, os
sys.path.insert(0,'/home/claude/remix'); from mixer import *
ALLOWED=('/home/claude/epidemic/liberty_city.mp3','/home/claude/epidemic/right_way.mp3','Electronic/Backbeat.mp3','Electronic/Beat One.mp3','Upbeat/Advertime.mp3')
def _check(plan):
    for _,p in plan:
        assert any(p.endswith(a) for a in ALLOWED), 'Musique interdite par Serge (style Tetris/pin pin pin, ex 3 am West End): '+p
def bed(tl, plan, TOT):
    """plan: list of (chapter_cnum_or_None_for_start, path). switch at chapter scene start"""
    N=int(SR*TOT); out=np.zeros(N)
    starts=[0.0]
    for cn,p in plan[1:]:
        starts.append(cn*TOT if isinstance(cn,float) else [s['start'] for s in tl if s['kind']=='chapter' and s['spec']['cnum']==cn][0])
    starts.append(TOT); X=int(SR*1.5)
    for i,(cn,p) in enumerate(plan):
        m=rd(p); m=m/ (np.sqrt(np.mean(m**2))+1e-9)*0.1
        a=int(SR*starts[i]); b=min(N,int(SR*starts[i+1])+X)
        seg=np.tile(m,int((b-a)/len(m))+1)[:b-a].copy()
        if i>0: seg[:X]*=np.linspace(0,1,X)
        if b<N: seg[-X:]*=np.linspace(1,0,X)
        out[a:b]+=seg
    return out
def run(tlp, plan, outp):
    _check(plan)
    tl=json.load(open(tlp)); TOT=tl[-1]['start']+tl[-1]['dur']+1.5
    N=int(SR*TOT); voice=np.zeros(N); fx=np.zeros(N)
    def put(buf,x,t,g=1.0):
        a=int(SR*t); b=min(len(buf),a+len(x)); buf[a:b]+=g*x[:b-a]
    wh=rd(SK+'whooshes/whoosh-fast-soft.wav')
    imp=rd(SK+'impacts/'+sorted(os.listdir(SK+'impacts'))[0])
    for k,s in enumerate(tl):
        put(voice, rd(s['wav']), s['vs'])
        if k>0: put(fx, wh, max(0,s['start']-0.12), 0.35)
        if s['kind'] in ('counter','chapter','verdict','map'): put(fx, imp, s['start']+0.2, 0.45)
    return mix(voice,fx,bed(tl,plan,TOT),outp,under=22.0,gap=15.0)
F='/home/claude/0lhi/freepd/'
if __name__=='__main__':
    plan=[(None,F+'Electronic/Backbeat.mp3'),('4',F+'Electronic/Beat One.mp3'),('7',F+'Upbeat/Advertime.mp3')]
    print(run(sys.argv[1], plan, sys.argv[2]))
