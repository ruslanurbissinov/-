import numpy as np, wave, sys, importlib, os
mod, dattr, sattr, tag, title = sys.argv[1:6]
sys.argv=["x","lib"]
M=importlib.import_module(mod)
durs=getattr(M,dattr); texts=[s[0] for s in getattr(M,sattr)]
sr=44100; T=sum(durs); n=int(T*sr); rng=np.random.default_rng(13); out=np.zeros(n)
def add(sig,at,g):
    i=int(at*sr); j=min(n,i+len(sig)); out[i:j]+=g*sig[:j-i]
def tone(f,L):
    tt=np.arange(int(L*sr))/sr; e=np.exp(-tt/(L*0.35)); e[:200]*=np.linspace(0,1,200); return np.sin(2*np.pi*f*tt)*e
def whoosh(L=0.3):
    x=rng.standard_normal(int(L*sr)); x=np.convolve(x,np.ones(8)/8,'same'); return x*np.sin(np.linspace(0,np.pi,len(x)))**2*0.5
st=np.cumsum([0]+durs[:-1])
for s in st[1:]: add(whoosh(),s-0.15,0.5)
for s,d,tx in zip(st,durs,texts):
    ws=tx.replace(" — "," — ").split(" "); ch=M.chunks(ws); tot=sum(len(c) for c in ch); t0=0.2
    for c in ch:
        L=(d-0.6)*len(c)/tot
        if os.environ.get('NOTICK'): t0+=L; continue
        for i in range(len(c)): add(tone(1500,0.03),s+t0+i*L*0.45/len(c),0.03)
        t0+=L
add(tone(523,0.8)+tone(659,0.8)+tone(784,0.8),T-3.0,0.12)
out/=np.abs(out).max(); out*=0.8
with wave.open(f'sfx_{tag}.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out*32767).astype(np.int16).tobytes())
o=[f"ОЗВУЧКА — ГАЗОВИК «{title}» (один блок = одна сцена)",""]; tt=0
for i,(s,d) in enumerate(zip(texts,durs)):
    o.append(f"[{i+1:02d}] [{int(tt//60)}:{tt%60:04.1f}] {s}"); tt+=d
open(f"ozvuchka_{tag}.txt","w").write("\n".join(o)+"\n")
