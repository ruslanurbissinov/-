import numpy as np, wave, json, sys, os
HUM=0.25
os.environ["PART"]=sys.argv[1]
sys.argv=["x","lib"]
import make2
durs=make2.DURS; texts=[s[0] for s in make2.S]
sr=44100; T=sum(durs); n=int(T*sr); rng=np.random.default_rng(1); t=np.arange(n)/sr
b=np.cumsum(rng.standard_normal(n)); b-=np.convolve(b,np.ones(2000)/2000,'same'); b/=np.abs(b).max()
out=HUM*(0.16*b+0.04*np.sin(2*np.pi*50*t)+0.025*np.sin(2*np.pi*100*t))
def add(sig,at,g=1.0):
    i=int(at*sr); j=min(n,i+len(sig)); out[i:j]+=g*sig[:j-i]
def tone(f,L):
    tt=np.arange(int(L*sr))/sr; e=np.exp(-tt/(L*0.35)); e[:200]*=np.linspace(0,1,200); return np.sin(2*np.pi*f*tt)*e
def whoosh(L=0.3):
    x=rng.standard_normal(int(L*sr)); x=np.convolve(x,np.ones(8)/8,'same'); return x*np.sin(np.linspace(0,np.pi,len(x)))**2*0.5
st=np.cumsum([0]+durs[:-1])
for s in st[1:]: add(whoosh(),s-0.15,0.5)
add(tone(880,0.4)+0.5*tone(1320,0.4),0.05,0.25)
for s,d,tx in zip(st,durs,texts):
    ws=tx.split(); ch=make2.chunks(ws); tot=len(ws); t0=0.2
    for c in ch:
        L=(d-0.6)*len(c)/tot
        for i in range(len(c)): add(tone(1500,0.03),s+t0+i*L*0.85/len(c),0.04)
        t0+=L
add(tone(523,0.8)+tone(659,0.8)+tone(784,0.8),T-3.0,0.12)
f=np.ones(n); f[-sr:]=np.linspace(1,0,sr); f[:int(.3*sr)]=np.linspace(0,1,int(.3*sr)); out*=f; out=out/np.abs(out).max()*0.8
with wave.open(f'sfx_p{os.environ["PART"]}.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out*32767).astype(np.int16).tobytes())
