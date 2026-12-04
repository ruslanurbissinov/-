import numpy as np, sys, json, re
sys.argv=["x","lib"]
import align, dobycha
D=77.715
tx=[s[0] for s in dobycha.DS]
c,S,b,r=align.align(tx)
nuc=align.nuc
bounds=[0.0]+b+[D]          # sentence j: bounds[j]..bounds[j+1]
def captoks(text):
    return text.replace(" — ", " — ").replace("18 %", "18 %").replace("20 %", "20 %").replace("1 %", "1 %").replace("0,1 МПа", "0,1 МПа").replace("500 мм", "500 мм").split(" ")
V=align.V
# scene start = start of its first sentence
first={}
for j,(i,s) in enumerate(S):
    first.setdefault(i,j)
starts=[bounds[first[i]] for i in range(len(tx))]
starts[0]=0.0
durs=[starts[i+1]-starts[i] for i in range(len(tx)-1)]+[D+1.8-starts[-1]]
WT={}
for i,t in enumerate(tx):
    toks=captoks(t)
    # sentence vowel ranges inside scene
    sj=[j for j,(si,_) in enumerate(S) if si==i]
    sv=[align.vow(S[j][1]) for j in sj]
    cum=0; times=[]
    # map each token to sentence by cumulative vowels
    tv=[sum(ch in V for ch in w) for w in toks]
    total=sum(tv); acc=0
    edges=np.cumsum([0]+sv)
    for w,v in zip(toks,tv):
        # which sentence
        k=int(np.searchsorted(edges,acc,side='right')-1); k=min(k,len(sj)-1)
        j=sj[k]; a0,a1=bounds[j],bounds[j+1]
        ns=nuc[(nuc>=a0)&(nuc<a1)]
        frac=(acc-edges[k])/max(1,sv[k])
        tt=ns[min(len(ns)-1,int(frac*len(ns)))] if len(ns) else a0+frac*(a1-a0)
        times.append(round(max(0.0,tt-0.08-starts[i]),3))
        acc+=v
    WT[t]=times
json.dump({"durs":durs,"wt":WT},open('vtiming_dobycha.json','w'),ensure_ascii=False)
print([round(x,2) for x in durs], sum(durs))
print(WT[tx[0]])
