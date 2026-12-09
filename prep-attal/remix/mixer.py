import numpy as np, subprocess, soundfile as sf
SR=48000
SK='/home/claude/sfx/'
def rd(p):
    a=subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(a,np.float32).astype(np.float64)
def _rms_db(x):
    return 20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
def mix(voice,fx,bed,outp,under=22.0,gap=15.0):
    N=max(len(voice),len(bed)); v=np.zeros(N); v[:len(voice)]=voice; b=np.zeros(N); b[:len(bed)]=bed; f=np.zeros(N); f[:len(fx)]=fx
    h=SR//50; n=N//h
    env=np.sqrt((v[:n*h].reshape(n,h)**2).mean(1)); vr=np.sqrt(np.mean(v[v!=0]**2)) if np.any(v) else 1e-3
    speak=env>vr*0.1
    # hold speech state 0.4s to avoid pumping
    k=int(0.4*50); sp=speak.copy()
    for i in range(1,k): sp[:-i]|=speak[i:]; sp[i:]|=speak[:-i]
    vdb=_rms_db(v[v!=0]) if np.any(v) else -20
    bdb=_rms_db(b[b!=0]) if np.any(b) else -20
    g_sp=10**((vdb-under-bdb)/20); g_gp=10**((vdb-gap-bdb)/20)
    g=np.where(sp,g_sp,g_gp).astype(float)
    # smooth gains 0.3s
    w=int(0.3*50); g=np.convolve(g,np.ones(w)/w,mode='same')
    G=np.repeat(g,h); G=np.concatenate([G,np.full(N-len(G),G[-1] if len(G) else g_gp)])
    out=v+b*G+f
    pk=np.max(np.abs(out)); out=out/pk*0.89 if pk>0.89 else out
    sf.write(outp,np.stack([out,out],1).astype(np.float32),SR)
    sp_mask=np.repeat(sp,h)[:N]
    return dict(voice_db=round(vdb,1),bed_under_speech_db=round(_rms_db((b*G)[:len(sp_mask)][sp_mask]) if sp_mask.any() else 0,1),bed_gap_db=round(_rms_db((b*G)[:len(sp_mask)][~sp_mask]) if (~sp_mask).any() else 0,1))
