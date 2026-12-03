"""Lit un fichier .pth PyTorch sans PyTorch et sauve les poids en npz."""
import zipfile, pickle, numpy as np, sys
DT={'FloatStorage':np.float32,'HalfStorage':np.float16,'DoubleStorage':np.float64,'LongStorage':np.int64}
def load(path):
    z=zipfile.ZipFile(path); root=z.namelist()[0].split('/')[0]
    class Stor: 
        def __init__(s,dt,key): s.dt=dt; s.key=key
    def rebuild(storage,offset,size,stride,*a):
        buf=np.frombuffer(z.read(f'{root}/data/{storage.key}'),dtype=storage.dt)
        n=int(np.prod(size)) if size else 1
        arr=np.lib.stride_tricks.as_strided(buf[offset:],shape=size,strides=[s*buf.itemsize for s in stride]) if size else buf[offset:offset+1]
        return np.array(arr)
    class U(pickle.Unpickler):
        def find_class(s,mod,name):
            if name=='_rebuild_tensor_v2': return rebuild
            if name in DT: return name
            if mod=='collections' and name=='OrderedDict':
                import collections; return collections.OrderedDict
            return super().find_class(mod,name)
        def persistent_load(s,pid):
            _,typ,key,loc,n=pid; return Stor(DT.get(typ if isinstance(typ,str) else typ,np.float32),key)
    return U(z.open(f'{root}/data.pkl')).load()
d=load(sys.argv[1]); d=d.get('params',d.get('params_ema',d))
np.savez(sys.argv[2],**{k:v for k,v in d.items()}); print(len(d),'tenseurs', list(d)[:3])
