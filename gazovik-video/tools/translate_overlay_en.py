import cv2, numpy as np, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont
SRC="/mnt/user-data/uploads/7c1279cd-NVIDIA.mp4"
W,H,FPS=1080,1920,30
FB="/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
FBB="/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
GREEN=(120,220,70); WHITE=(255,255,255); DARK=(20,30,20)
# label: (t0,t1, bbox, english, mode, fontsize, color, angle)
# mode: 'dark' = text on dark bg, 'onlight' = dark text on light, 'onpill' = dark text on green pill, 'red' = red stamp
L=[
 (1.8,6.2,(230,930,850,1015),"Where does the name come from?","dark",40,WHITE,0),
 (3.2,6.2,(300,1195,780,1275),"out of envy","onpill",54,DARK,0),
 (7.0,15.0,(160,545,920,622),"3 engineers · graphics chips","dark",38,WHITE,0),
 (10.8,15.0,(245,1355,500,1420),"Name:","onlight",36,(40,40,48),0),
 (14.8,24.0,(225,380,835,468),"COMPANY REGISTRATION","onlight",36,(40,40,48),-2),
 (14.8,24.0,(205,765,475,835),"Name:","onlight",38,(40,40,48),-2),
 (20.6,24.0,(180,185,900,265),"“a new venture”","dark",40,WHITE,0),
 (24.6,32.2,(360,310,720,380),"first chip","dark",36,WHITE,0),
 (37.3,41.0,(150,780,930,1030),"TAKEN","red",86,(215,45,60),-12),
 (40.3,47.0,(400,400,685,470),"Latin","dark",36,WHITE,0),
 (42.3,47.0,(345,820,735,895),"= “envy”","onpill",44,DARK,0),
 (43.8,47.0,(400,1365,685,1425),"competitors","dark",30,(200,205,200),0),
 (51.3,55.4,(130,850,950,920),"from paperwork to a global brand","dark",38,WHITE,0),
 (55.3,60.0,(20,365,1060,490),"TECH STORIES","dark",62,WHITE,0),
 (55.6,60.0,(215,1025,455,1100),"Save","dark",44,WHITE,0),
 (55.6,60.0,(600,1025,910,1100),"Follow","dark",44,WHITE,0),
]
SUBS=[(0.5,2.95,"Where did the name Nvidia come from?"),
 (2.95,5.5,"Short answer: out of envy."),
 (6.0,8.95,"In 1993, three"),
 (8.95,12.45,"engineers start a graphics chip company"),
 (12.45,14.5,"— but it has no name."),
 (15.0,18.45,"The lawyer needs to put something on the papers."),
 (18.45,20.45,"He writes two letters: NV —"),
 (20.45,23.5,"new venture, “a new business.”"),
 (24.0,27.45,"Funny enough, the founders had already"),
 (27.45,29.95,"jokingly named their first chip NV1. So they need"),
 (29.95,32.0,"a word with these letters."),
 (32.5,34.95,"They flip through dictionaries in many languages, even"),
 (34.95,37.45,"Latin. Nvision? Taken:"),
 (37.45,40.45,"it was already a brand of toilet paper."),
 (40.45,43.45,"Then they find the Latin invidia — “envy.”"),
 (43.45,47.0,"Let competitors turn green with envy!"),
 (47.5,49.95,"Drop the first letter — and you get"),
 (49.95,52.95,"Nvidia. A name made up for paperwork"),
 (52.95,55.45,"became a global brand."),
 (55.45,57.45,"Save and follow for more"),
 (57.45,59.7,"stories about technology.")]
SUB_BAND=(0,1515,1080,1830)
fS=ImageFont.truetype(FB,50)
def text_mask(fr,bb,mode):
    x0,y0,x1,y1=bb; reg=fr[y0:y1,x0:x1].astype(np.int16)
    if mode=='red':
        b,g,r=reg[...,0],reg[...,1],reg[...,2]
        m=((r>120)&(r-g>60)&(r-b>40))
    else:
        border=np.concatenate([reg[0],reg[-1],reg[:,0],reg[:,-1]])
        bg=np.median(border,axis=0)
        diff=np.abs(reg-bg).sum(axis=2)
        m=diff>(70 if mode!='dark' else 60)
    m=m.astype(np.uint8)*255
    m=cv2.dilate(m,np.ones((5,5),np.uint8),iterations=2 if mode!='red' else 3)
    full=np.zeros(fr.shape[:2],np.uint8); full[y0:y1,x0:x1]=m
    return full
def sub_mask(fr):
    x0,y0,x1,y1=SUB_BAND; reg=fr[y0:y1].astype(np.int16)
    lum=reg.max(axis=2)
    m=(lum>80).astype(np.uint8)*255
    m=cv2.dilate(m,np.ones((5,5),np.uint8),iterations=2)
    full=np.zeros(fr.shape[:2],np.uint8); full[y0:y1]=m
    return full
REF={}
def draw_label(img,lab,alpha):
    t0,t1,bb,txt,mode,fs,col,ang=lab
    if alpha<=0.02: return
    x0,y0,x1,y1=bb; cx,cy=(x0+x1)/2,(y0+y1)/2
    f=ImageFont.truetype(FBB if mode=='red' else FB,fs)
    tmp=Image.new("RGBA",(1100,300)); d=ImageDraw.Draw(tmp)
    w=d.textlength(txt,font=f)
    if mode=='red':
        d.rounded_rectangle((550-w/2-28,150-fs*0.75,550+w/2+28,150+fs*0.75),18,outline=col+(int(255*alpha),),width=10)
    d.text((550,150),txt,font=f,fill=col+(int(255*alpha),),anchor="mm")
    if ang: tmp=tmp.rotate(-ang if mode!='red' else -ang,resample=Image.BICUBIC,center=(550,150))
    img.alpha_composite(tmp,(int(cx-550),int(cy-150)))
def draw_sub(img,t):
    cur=None
    for s in SUBS:
        if s[0]<=t<s[1]: cur=s
    if not cur: return
    t0,t1,txt=cur; words=txt.split(); d=ImageDraw.Draw(img)
    lines=[];ln=[]
    for w in words:
        if d.textlength(" ".join(ln+[w]),font=fS)>940 and ln: lines.append(ln); ln=[w]
        else: ln.append(w)
    lines.append(ln)
    k=min(len(words)-1,int((t-t0)/max(0.01,(t1-t0)*0.9)*len(words)))
    a=min(1,(t-t0)/0.15); A=int(255*a)
    y=1640-(len(lines)-1)*32; i=0
    for ln in lines:
        tw=d.textlength(" ".join(ln),font=fS); x=540-tw/2
        for w in ln:
            c=GREEN if i==k else WHITE
            d.text((x,y),w,font=fS,fill=c+(A,),anchor="lm"); x+=d.textlength(w+" ",font=fS); i+=1
        y+=64
def main(a,b,out):
    cap=cv2.VideoCapture(SRC); cap.set(cv2.CAP_PROP_POS_FRAMES,a)
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","19","-preset","veryfast","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    for n in range(a,b):
        ok,fr=cap.read()
        if not ok: break
        t=n/FPS
        mask=sub_mask(fr); act=[]
        for li,lab in enumerate(L):
            if lab[0]<=t<=lab[1]:
                m=text_mask(fr,lab[2],lab[4]); c=int((m>0).sum())
                ref=REF.get(li,1); act.append((lab,min(1,c/ref) if ref else 0)); mask|=m
        fr=cv2.inpaint(fr,mask,4,cv2.INPAINT_TELEA)
        img=Image.fromarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)).convert("RGBA")
        for lab,al in act: draw_label(img,lab,al)
        draw_sub(img,t)
        p.stdin.write(img.convert("RGB").tobytes())
    p.stdin.close(); p.wait()
def calib():
    cap=cv2.VideoCapture(SRC); out={}
    for li,lab in enumerate(L):
        best=0
        for tt in np.linspace(lab[0]+0.3,lab[1]-0.2,8):
            cap.set(cv2.CAP_PROP_POS_FRAMES,min(1785,int(tt*FPS))); ok,fr=cap.read()
            if not ok: continue
            best=max(best,int((text_mask(fr,lab[2],lab[4])>0).sum()))
        out[li]=best*0.85
    return out
import json,os
if os.path.exists("/home/claude/nv/ref.json"): REF={int(k):v for k,v in json.load(open("/home/claude/nv/ref.json")).items()}
if __name__=="__main__":
    if sys.argv[1]=="calib": json.dump(calib(),open("/home/claude/nv/ref.json","w")); print(open("/home/claude/nv/ref.json").read())
    elif sys.argv[1]=="still":
        cap=cv2.VideoCapture(SRC)
        for ts in sys.argv[2:]:
            n=int(float(ts)*FPS); main(n,n+1,f"/tmp/nv/st_{ts}.mp4")
            subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"/tmp/nv/st_{ts}.mp4","-frames:v","1",f"/tmp/nv/st_{ts}.png"])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); main(a,b,sys.argv[4])
