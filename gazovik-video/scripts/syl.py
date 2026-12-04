import numpy as np, wave, re, sys, importlib, json
from scipy.signal import butter, sosfiltfilt, find_peaks
w=wave.open('voice2.wav'); sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
sos=butter(4,[300,2500],'band',fs=sr,output='sos'); b=sosfiltfilt(sos,a)
hop=int(0.01*sr); n=len(b)//hop
env=np.sqrt((b[:n*hop].reshape(n,hop)**2).mean(1))
k=np.hanning(7); env=np.convolve(env,k/k.sum(),'same')
db=20*np.log10(env+1e-9)
thr=np.percentile(db,30)+8
pk,_=find_peaks(db,distance=9,prominence=4,height=thr)
nuc=pk*0.01
np.save('nuclei.npy',nuc)
print("nuclei",len(nuc),"dur",len(a)/sr)
V="аеёиоуыэюяАЕЁИОУЫЭЮЯ"
def vow(s): return sum(c in V for c in s)
sys.argv=["x","lib"]
for mod,attr in [("ukpg","US"),("dobycha","DS"),("gorby","GSC"),("grs","RS"),("gtk","TS"),("gas","GS"),("pumps","PS")]:
    M=importlib.import_module(mod); tx=" ".join(s[0] for s in getattr(M,attr))
    print(mod, vow(tx))
