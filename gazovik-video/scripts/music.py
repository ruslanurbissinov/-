import numpy as np, wave, sys
from scipy.signal import lfilter, butter
L=float(sys.argv[1]); out=sys.argv[2]; sr=44100; n=int(L*sr); t=np.arange(n)/sr
bpm=96; beat=60/bpm; bar=4*beat
mid=lambda m:440*2**((m-69)/12)
# original progression in D minor: Dm Bb F C | Dm Gm Bb A
prog=[[50,53,57],[46,50,53],[53,57,60],[48,52,55],[50,53,57],[43,46,50],[46,50,53],[45,49,52]]
mix=np.zeros(n)
def env_ad(m,a,d):
    e=np.exp(-np.arange(m)/(d*sr)); k=int(a*sr); e[:k]*=np.linspace(0,1,k); return e
def put(sig,at,g):
    i=int(at*sr); j=min(n,i+len(sig)); 
    if i<n: mix[i:j]+=g*sig[:j-i]
rng=np.random.default_rng(3)
nb=int(L/bar)+1
for b in range(nb):
    ch=prog[b%8]; t0=b*bar; m=int(bar*sr)+int(0.5*sr); tt=np.arange(m)/sr
    # pad: detuned saws via additive, soft
    pad=np.zeros(m)
    for note in ch:
        for det in (-0.004,0.004):
            f=mid(note+12)*(1+det)
            for h in range(1,7): pad+=np.sin(2*np.pi*f*h*tt+rng.random()*6)/h**1.6
    e=np.minimum(1,tt/0.6)*np.minimum(1,(m/sr-tt)/0.5)
    put(pad*e,t0,0.025)
    # bass
    for q in range(4):
        f=mid(ch[0]-12); m2=int(beat*0.95*sr); t2=np.arange(m2)/sr
        put((np.sin(2*np.pi*f*t2)+0.3*np.sin(4*np.pi*f*t2))*env_ad(m2,0.01,0.35),t0+q*beat,0.16 if b>=2 else 0)
    # arpeggio 8ths (starts bar 4)
    if b>=4 and b<nb-2:
        pat=[0,1,2,1,0,2,1,2]
        for q in range(8):
            note=ch[pat[q]]+24; f=mid(note); m2=int(0.4*sr); t2=np.arange(m2)/sr
            s=np.sin(2*np.pi*f*t2)+0.25*np.sin(4*np.pi*f*t2)
            put(s*env_ad(m2,0.003,0.12),t0+q*beat/2,0.05)
    # drums (from bar 2)
    if 2<=b<nb-2:
        for q in (0,2):
            m2=int(0.25*sr); t2=np.arange(m2)/sr; f=60*np.exp(-t2*18)+45
            put(np.sin(2*np.pi*np.cumsum(f)/sr)*env_ad(m2,0.002,0.09),t0+q*beat,0.35)
        for q in range(8):
            m2=int(0.06*sr); x=rng.standard_normal(m2); x=lfilter(*butter(2,7000/(sr/2),'high'),x)
            put(x*env_ad(m2,0.001,0.015),t0+q*beat/2,0.05 if q%2 else 0.03)
        m2=int(0.18*sr); x=rng.standard_normal(m2); x=lfilter(*butter(2,[1500/(sr/2),5000/(sr/2)],'band'),x)
        put(x*env_ad(m2,0.002,0.05),t0+3*beat,0.12)
# master: fades, normalize
f=np.ones(n); fi=int(1.5*sr); fo=int(3*sr); f[:fi]=np.linspace(0,1,fi); f[-fo:]=np.linspace(1,0,fo)
mix*=f; mix=np.tanh(mix*1.2); mix/=np.abs(mix).max()
st=np.stack([mix,np.roll(mix,int(0.012*sr))],1)
with wave.open(out,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st*0.9*32767).astype(np.int16).tobytes())
