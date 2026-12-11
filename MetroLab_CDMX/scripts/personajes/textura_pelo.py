import numpy as np,sys
from PIL import Image
NS=int(sys.argv[1]) if len(sys.argv)>1 else 70;OUTP=sys.argv[2] if len(sys.argv)>2 else '../n/pelo_mechon.png';THK=float(sys.argv[3]) if len(sys.argv)>3 else 1.0
rng=np.random.default_rng(7)
W,H,S=512,1024,4
img=np.zeros((H*S//2,W*S//2,4),np.float32)  # sobremuestreo 2x
h,w=img.shape[:2]
ys=np.arange(h)/h
for i in range(NS):
    x0=rng.uniform(.03,.97);ph=rng.uniform(0,6.28);amp=rng.uniform(.004,.02);fr=rng.uniform(1,3)
    tone=rng.uniform(.55,1.25);ln=rng.uniform(.8,1.0);wd=rng.uniform(.0035,.007)*THK
    for yi in range(0,h):
        t=yi/h
        if t>ln:break
        x=(x0+(.5-x0)*.25*t*0+amp*np.sin(fr*6.28*t+ph)+ (x0-.5)*.08*t)*w
        k=wd*(1-.85*(t/ln)**1.5)*w
        xs=np.arange(max(0,int(x-k-2)),min(w,int(x+k+3)))
        a=np.clip(1-np.abs(xs-x)/max(k,.6),0,1)
        c=tone*(.55+.45*min(1,t*2.2))
        for xx,aa in zip(xs,a):
            if aa>img[yi,xx,3]:img[yi,xx]=[c,c,c,aa]
rgb=np.clip(img[...,:3],0,1.4)/1.4
out=np.concatenate([rgb,img[...,3:]],-1)
im=Image.fromarray((out*255).astype(np.uint8),'RGBA').resize((W,H),Image.LANCZOS)
im.save(OUTP);print(im.size,np.asarray(im)[...,3].mean())
