import json,sys,base64
arr=json.load(open(sys.argv[1]))
t=arr[0]['text']; d=json.loads(t)
def find(o,path=""):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,str) and len(v)<300: print(path+"/"+k, v[:120])
            find(v,path+"/"+k)
find(d)
def get(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,str) and len(v)>100000: return v
            r=get(v)
            if r: return r
b=get(d); open(sys.argv[2],'wb').write(base64.b64decode(b))
