"""kimg.py : 글자 그림 다시 그리기 도구 (팔레트 그림)"""
import sys,numpy as np;sys.path.insert(0,'tools')
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
G='tools/Galmuri%s.ttf'
@lru_cache(None)
def font(f,s): return ImageFont.truetype(f,s)
def pal(b): 
    a=np.frombuffer(b[:512],'<u2').astype(int);return np.stack([(a&31)<<3,(a>>5&31)<<3,(a>>10&31)<<3],-1),a
def near(rgb,P,ok):
    """rgb(H,W,3) → 가장 가까운 팔레트 번호(ok 목록 안)"""
    ok=np.asarray(ok);D=((rgb.reshape(-1,1,3).astype(float)-P[ok][None])**2*np.array([.3,.59,.11])).sum(2)
    return ok[D.argmin(1)].reshape(rgb.shape[:2]).astype('u1')
def bits(t,f,s,gap=1,ink=False):
    """갈무리 원래 크기 글자 마스크. 기본은 글꼴 고유 간격(gap 1 = 그대로, 더 크면 자간만 넓힘), ink=True면 획 사이를 gap 칸으로"""
    F=font(f,s)
    H=s*3;o=np.zeros((H,s*3*(len(t)+1)));x=s
    for c in t:
        if c==' ': x+=int(round(F.getlength(' ')))+gap-1;continue
        m=Image.new('L',(H,H));dr=ImageDraw.Draw(m);dr.fontmode='1';dr.text((s//2,s//2),c,font=F,fill=255);a=np.asarray(m)/255.
        if ink:
            q=np.where(a.any(0))[0];a=a[:,q[0]:q[-1]+1];o[:,x:x+a.shape[1]]=np.maximum(o[:,x:x+a.shape[1]],a);x+=a.shape[1]+gap
        else:
            k=x-s//2;o[:,k:k+H]=np.maximum(o[:,k:k+H],a);x+=int(round(F.getlength(c)))+gap-1
    y=np.where(o.any(1))[0];q=np.where(o.any(0))[0];return o[y[0]:y[-1]+1,q[0]:q[-1]+1]
def fit(t,W,H=12,gap=1):
    """폭 W·높이 H 안에 원래 크기로 들어가는 가장 큰 갈무리(14→11→9→7)"""
    for n,s in (('14',15),('11',12),('9',10),('7',8)):
        for g,i in [(g,False) for g in range(gap,0,-1)]+[(1,True)]:
            m=bits(t,G%n,s,g,i)
            if m.shape[1]<=W and m.shape[0]<=H: FIT[t]=n;return m
    raise SystemExit('안 들어감 '+t)
FIT={}
def place(shape,m,x,y):
    o=np.zeros(shape);h,w=m.shape;h=min(h,shape[0]-y);w=min(w,shape[1]-x);o[y:y+h,x:x+w]=m[:h,:w];return o
def sh(a,dx,dy):
    o=np.zeros_like(a);H,W=a.shape
    o[max(dy,0):H+min(dy,0),max(dx,0):W+min(dx,0)]=a[max(-dy,0):H+min(-dy,0),max(-dx,0):W+min(-dx,0)];return o
def mix(o,a,c): return o*(1-a[...,None])+np.asarray(c,float)*a[...,None]
def center(m,x0,x1,y0,y1): return x0+(x1-x0+1-m.shape[1])//2, y0+(y1-y0+1-m.shape[0]+1)//2
