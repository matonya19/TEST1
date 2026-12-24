import sys;sys.path.insert(0,'cvlib')
import cv2,numpy as np,glob,os
fr=sorted(glob.glob('k6f/f*.png'))
logo=cv2.imread('/home/user/TEST1/reel-oge-words/logo_w.png',cv2.IMREAD_UNCHANGED)
X0,Y0,X1,Y1=150,820,850,1400
ref=cv2.imread(fr[0])[Y0:Y1,X0:X1]
# sample bg colour of teal panel: take median of bluish-teal pixels
hsv=cv2.cvtColor(ref,cv2.COLOR_BGR2HSV)
def mask_of(img):
    hsv=cv2.cvtColor(img,cv2.COLOR_BGR2HSV)
    return cv2.inRange(hsv,(82,25,120),(108,140,235))
quads=[]
for f in fr:
    im=cv2.imread(f)[Y0:Y1,X0:X1]
    m=mask_of(im)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    cs=[c for c in cs if cv2.contourArea(c)>6000]
    if not cs: quads.append(None);continue
    c=max(cs,key=cv2.contourArea);h=cv2.convexHull(c)
    eps=0.02*cv2.arcLength(h,True);a=cv2.approxPolyDP(h,eps,True)
    if len(a)!=4:
        r=cv2.minAreaRect(h);a=cv2.boxPoints(r).reshape(-1,1,2)
    p=a.reshape(4,2).astype(np.float32)
    # order tl,tr,br,bl
    s=p.sum(1);d=np.diff(p,axis=1).ravel()
    q=np.array([p[np.argmin(s)],p[np.argmin(d)],p[np.argmax(s)],p[np.argmax(d)]])
    quads.append(q+[X0,Y0])
print(sum(q is None for q in quads),'missing of',len(quads))
# fill missing + smooth
last=None
for i,q in enumerate(quads):
    if q is None: quads[i]=last
    else:last=q
for i in range(len(quads)-1,-1,-1):
    if quads[i] is None: quads[i]=quads[i+1]
Q=np.array(quads);k=5
Qs=np.array([Q[max(0,i-k):i+k+1].mean(0) for i in range(len(Q))])
os.makedirs('k6o',exist_ok=True)
lh,lw=logo.shape[:2]
W,H=520,620
card=np.zeros((H,W,4),np.uint8);card[...,:3]=(0xd8,0x57,0x24);card[...,3]=255
sc=0.78*W/lw;lg=cv2.resize(logo,(int(lw*sc),int(lh*sc)),interpolation=cv2.INTER_AREA)
ox=(W-lg.shape[1])//2;oy=(H-lg.shape[0])//2
a=lg[...,3:4]/255.0
card[oy:oy+lg.shape[0],ox:ox+lg.shape[1],:3]=(lg[...,:3]*a+card[oy:oy+lg.shape[0],ox:ox+lg.shape[1],:3]*(1-a)).astype(np.uint8)
src=np.float32([[0,0],[W,0],[W,H],[0,H]])
for f,q in zip(fr,Qs):
    im=cv2.imread(f)
    # expand quad ~3% around centroid
    c=q.mean(0);qe=(q-c)*1.045+c
    M=cv2.getPerspectiveTransform(src,qe.astype(np.float32))
    w=cv2.warpPerspective(card,M,(im.shape[1],im.shape[0]),flags=cv2.INTER_AREA)
    al=(w[...,3:4]/255.0)
    # slightly soften edge
    al=cv2.GaussianBlur(al,(3,3),0)[...,None] if al.ndim==2 else cv2.GaussianBlur(al[...,0],(3,3),0)[...,None]
    out=(w[...,:3]*al+im*(1-al)).astype(np.uint8)
    cv2.imwrite('k6o/'+os.path.basename(f),out)
