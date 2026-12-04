import numpy as np, re, sys, importlib, json
V="аеёиоуыэюяАЕЁИОУЫЭЮЯ"
def vow(s): return max(1,sum(c in V for c in s))
nuc=np.load('nuclei.npy'); D=77.715
P=[tuple(map(float,l.split())) for l in open('pauses.txt')]
cand=[(a+b)/2 for a,b in P if b<D-0.2 and a>0.3]; wd=[b-a for a,b in P if b<D-0.2 and a>0.3]
def cnt(a,b): return int(((nuc>=a)&(nuc<b)).sum())
def sents_of(texts):
    out=[]
    for i,t in enumerate(texts):
        for s in re.split(r'(?<=[.?!])\s+',t):
            if s.strip(): out.append((i,s))
    return out
def align(texts):
    S=sents_of(texts); v=[vow(s) for _,s in S]; r=len(nuc)/sum(v)
    n=len(S); m=len(cand); INF=1e18
    def seg(j,a,b): e=v[j]*r; return (cnt(a,b)-e)**2/(e+3)
    dp=np.full((n-1,m),INF); bk=np.full((n-1,m),-1,int)
    for k in range(m): dp[0,k]=seg(0,0,cand[k])-1.5*wd[k]
    for j in range(1,n-1):
        for k in range(j,m):
            best=INF;bi=-1
            for kp in range(j-1,k):
                x=dp[j-1,kp]+seg(j,cand[kp],cand[k])
                if x<best: best=x;bi=kp
            dp[j,k]=best-1.5*wd[k]; bk[j,k]=bi
    tot=INF;kk=-1
    for k in range(m):
        x=dp[n-2,k]+seg(n-1,cand[k],D)
        if x<tot: tot=x;kk=k
    path=[kk]
    for j in range(n-2,0,-1): kk=bk[j,kk]; path.append(kk)
    path=path[::-1]
    return tot/n, S, [cand[k] for k in path], r
if __name__=="__main__":
    sys.argv=["x","lib"]
    for mod,attr in [("ukpg","US"),("dobycha","DS"),("gorby","GSC"),("pumps","PS")]:
        M=importlib.import_module(mod); tx=[s[0] for s in getattr(M,attr)]
        c,S,b,r=align(tx); print(mod, round(c,2), "ratio", round(r,2))
