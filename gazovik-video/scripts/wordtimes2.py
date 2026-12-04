import numpy as np, sys, json, importlib
mod, attr, outp = sys.argv[1], sys.argv[2], sys.argv[3]
starts = [float(x) for x in sys.argv[4].split(",")]
sys.argv=["x","lib"]
import align
M=importlib.import_module(mod); tx=[s[0] for s in getattr(M,attr)]
nuc=align.nuc; D=77.715; V=align.V
ends=starts[1:]+[D]
def captoks(text):
    return text.replace(" — ", " — ").replace("18 %", "18 %").replace("20 %", "20 %").replace("1 %", "1 %").replace("0,1 МПа", "0,1 МПа").replace("500 мм", "500 мм").split(" ")
WT={}
for i,t in enumerate(tx):
    toks=captoks(t); tv=[max(1,sum(c in V for c in w)) for w in toks]; tot=sum(tv)
    ns=nuc[(nuc>=starts[i])&(nuc<ends[i])]
    acc=0; times=[]
    for v in tv:
        f=acc/tot
        tt=ns[min(len(ns)-1,int(round(f*len(ns))))] if len(ns) else starts[i]+f*(ends[i]-starts[i])
        times.append(round(float(max(0.0,tt-0.1-starts[i])),3)); acc+=v
    WT[t]=times
durs=[ends[i]-starts[i] for i in range(len(tx))]; durs[-1]+=1.8
json.dump({"durs":durs,"wt":WT},open(outp,"w"),ensure_ascii=False)
print([round(d,2) for d in durs], sum(durs))
