import numpy as np
from PIL import Image, ImageDraw, ImageFilter
S=8  # px per mm at render; output downsample 2x -> 4px/mm
def blank(wmm,lmm): return Image.new('L',(int(wmm*S),int(lmm*S)),0)
def blur(a,r):
    a=np.asarray(a,dtype=np.float32); H,W=a.shape; p=int(r*3)+2
    b=np.pad(a,p); fy=np.fft.fftfreq(b.shape[0])[:,None]; fx=np.fft.fftfreq(b.shape[1])[None,:]
    g=np.exp(-2*(np.pi*r)**2*(fx*fx+fy*fy))
    return np.real(np.fft.ifft2(np.fft.fft2(b)*g))[p:p+H,p:p+W].astype(np.float32)
def shade(mask_img, bowlterm=None, extra_h=None, thick=1.0, streak_axis=1, seed=1, tone=(0.80,0.81,0.83)):
    m=np.asarray(mask_img,dtype=np.float32)/255
    h=(blur(m,2.5*S/8)*0.5+blur(m,6*S/8)*0.5)*m*thick
    if extra_h is not None: h=h+extra_h*m
    gy,gx=np.gradient(h*60)
    nz=1/np.sqrt(gx*gx+gy*gy+1); nx=-gx*nz; ny=-gy*nz
    # environment: soft box light top-left, window streak
    L=np.array([-0.4,-0.55,0.73]);L/=np.linalg.norm(L)
    ndl=nx*L[0]+ny*L[1]+nz*L[2]
    H_,W_=m.shape; yy=np.mgrid[0:H_,0:W_][0]/H_
    base=0.60+0.16*np.sin(yy*3.1+0.6)            # slow room reflection along the length
    spec=np.clip(ndl,0,1)**40*0.9                 # tight highlight on bevels facing light
    dark=np.clip(-(nx*L[0]+ny*L[1]),0,1)**1.2*1.1 # bevels facing away go dark
    edge=(1-nz)
    rng=np.random.default_rng(seed)
    n=rng.standard_normal((max(2,H_//60),W_)).astype(np.float32)
    k=np.asarray(Image.fromarray(((n*30+128).clip(0,255)).astype(np.uint8)).resize((W_,H_),Image.BICUBIC),dtype=np.float32)/255-0.5
    fine=rng.standard_normal((H_//8,W_)).astype(np.float32)
    fine=np.asarray(Image.fromarray(((fine*25+128).clip(0,255)).astype(np.uint8)).resize((W_,H_),Image.BICUBIC),dtype=np.float32)/255-0.5
    v=base+(bowlterm if bowlterm is not None else 0)+spec-dark*0.55-edge*0.1+0.10*k+0.05*fine
    v=np.clip(v,0.05,1.0)
    rgb=np.stack([v*tone[0]/0.8,v*tone[1]/0.8,v*tone[2]/0.8],-1)
    rgb=np.clip(rgb,0,1)
    a=m
    img=Image.fromarray(np.dstack([(rgb*255).astype(np.uint8),(a*255).astype(np.uint8)]),'RGBA')
    return img.resize((img.width//2,img.height//2),Image.LANCZOS)

def korean_spoon():
    W,L=46,212; im=blank(W,L); d=ImageDraw.Draw(im); cx=W/2*S
    # bowl: slightly oval
    bw,bh=40,46; d.ellipse([cx-bw/2*S,2*S,cx+bw/2*S,(2+bh)*S],fill=255)
    # handle: long flat, narrow neck widening to 10mm end with rounded tip
    pts=[]
    for i in range(101):
        t=i/100; y=(40+t*(L-44)); w=3.2+ (7.5-3.2)*min(1,t*1.4)**1.5
        pts.append((cx-w/2*S,y*S))
    pts2=[(2*cx-x,y) for x,y in reversed(pts)]
    d.polygon(pts+pts2,fill=255); d.ellipse([cx-3.75*S,(L-9.5)*S,cx+3.75*S,(L-2)*S],fill=255)
    im=im.filter(ImageFilter.GaussianBlur(0.6))
    yy,xx=np.mgrid[0:im.height,0:im.width].astype(np.float32)
    r=np.sqrt(((xx-cx)/(bw/2*S))**2+((yy-(2+bh/2)*S)/(bh/2*S))**2)
    bowl=np.where(r<1,-(1-r**2)*0.9,0).astype(np.float32)
    bowl=blur(np.clip(bowl+1,0,1),3)-1
    dy=(yy-(2+bh/2)*S)/(bh/2*S); dx=(xx-cx)/(bw/2*S)
    inside=np.clip(1-r,0,1)**0.5*(r<1)
    bt=(0.30*(dy*0.8+dx*0.6)-0.12)*inside
    return shade(im,bowlterm=bt.astype(np.float32),extra_h=bowl*0.8,thick=0.35,seed=2)
def chopstick():
    W,L=10,225; im=blank(W,L); d=ImageDraw.Draw(im); cx=W/2*S
    d.polygon([(cx-1.5*S,2*S),(cx+1.5*S,2*S),(cx+3.2*S,(L-2)*S),(cx-3.2*S,(L-2)*S)],fill=255)
    # engraved band near top end
    im=im.filter(ImageFilter.GaussianBlur(0.5))
    yy=np.mgrid[0:im.height,0:im.width][0]
    band=np.where((yy>(L-55)*S)&(yy<(L-52)*S),-0.15,0)+np.where((yy>(L-30)*S)&(yy<(L-27)*S),-0.15,0)
    return shade(im,extra_h=band.astype(np.float32),thick=0.3,seed=3)
def fork():
    W,L=28,200; im=blank(W,L); d=ImageDraw.Draw(im); cx=W/2*S
    # head
    hp=[]
    for i in range(41):
        t=i/40; y=33+t*38; w=5+17.6*(1-t)**1.5
        hp.append((cx-w/2*S,y*S))
    d.polygon(hp+[(2*cx-x,y) for x,y in reversed(hp)],fill=255)
    for i in range(4):
        x=cx+(-9.4+i*6.27)*S; d.rounded_rectangle([x-1.9*S,2*S,x+1.9*S,40*S],radius=1.9*S,fill=255)
    # neck & handle
    pts=[]
    for i in range(101):
        t=i/100; y=58+t*(L-64); w=5+ (11-5)*min(1,t*1.3)**1.3
        pts.append((cx-w/2*S,y*S))
    d.polygon(pts+[(2*cx-x,y) for x,y in reversed(pts)],fill=255); d.ellipse([cx-5.5*S,(L-14)*S,cx+5.5*S,(L-2)*S],fill=255)
    im=im.filter(ImageFilter.GaussianBlur(0.6))
    return shade(im,thick=0.45,seed=4)
def knife():
    W,L=24,225; im=blank(W,L); d=ImageDraw.Draw(im); cx=W/2*S
    # blade: rounded tip, straight spine left, cutting edge right
    d.polygon([(cx-8*S,12*S),(cx-8*S,100*S),(cx+3*S,100*S),(cx+8*S,40*S),(cx+7*S,14*S)],fill=255)
    d.ellipse([cx-8*S,2*S,cx+7.5*S,26*S],fill=255)
    pts=[]
    for i in range(101):
        t=i/100; y=96+t*(L-102); w=6+(11-6)*min(1,t*2)
        pts.append((cx-w/2*S,y*S))
    d.polygon(pts+[(2*cx-x,y) for x,y in reversed(pts)],fill=255); d.ellipse([cx-5.5*S,(L-13)*S,cx+5.5*S,(L-2)*S],fill=255)
    im=im.filter(ImageFilter.GaussianBlur(0.6))
    return shade(im,thick=0.4,seed=5)
def save_set(parts,gap,name,angle=0):
    ws=[p.width for p in parts]; H=max(p.height for p in parts)
    c=Image.new('RGBA',(sum(ws)+gap*(len(parts)-1),H),(0,0,0,0)); x=0
    for p in parts: c.alpha_composite(p,(x,0)); x+=p.width+gap
    c.save(name)
save_set([korean_spoon(),chopstick(),chopstick()],-4,'/tmp/cut/sujeo-kr.png')
fork().save('/tmp/cut/fork.png'); knife().save('/tmp/cut/knife.png')
