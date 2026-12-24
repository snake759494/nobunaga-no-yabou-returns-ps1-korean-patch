"""gfx.py : 이름표(NAME1~3)와 지도 지명(NEW_MAP)을 갈무리 원래 크기로 다시 그림 → work/new"""
import sys,os,struct;sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
import kimg
from scipy.ndimage import label
NAMES='하타케야마 우에스기 호조 혼간지 아사쿠라 아네가코지 이마가와 도쿠가와 사이토 쓰쓰이 아자이 모모치 기타바타케 아시카가 미요시 다케다 오다'.split()   # DM_01~17
def load(p):
    d=bytearray(open(p,'rb').read());n=struct.unpack_from('<I',d,8)[0];o=8+n;w,h=struct.unpack_from('<HH',d,o+8);a=np.frombuffer(bytes(d[o+12:o+12+w*h*2]),'u1')
    P=np.frombuffer(bytes(d[20:20+32]),'<u2').astype(int);P=np.stack([P&31,P>>5&31,P>>10&31],1)*8
    return d,o+12,np.stack([a&15,a>>4],-1).reshape(h,w*4).copy(),P
def save(p,d,o,a):
    b=(a[:,::2]|a[:,1::2]<<4).astype('u1').tobytes();d[o:o+len(b)]=b;q=p.replace('work/ex','work/new');os.makedirs(os.path.dirname(q),exist_ok=True);open(q,'wb').write(d)
def mask(t,W,H,mx=14):
    """띄어쓰기 폭 4, 안 들어가면 글자 사이만 1픽셀씩 좁힘"""
    for n,s in(('14',15),('11',12),('9',10),('7',8)):
        if int(n)>mx: continue
        for g in(1,0):
            m=kimg.bits(t,kimg.G%n,s,g)
            if m.shape[1]<=W and m.shape[0]<=H: return m>0,n
    raise SystemExit(t)
if __name__=='__main__':
    for D,s in(('NAME1',''),('NAME2','A'),('NAME3','B')):
        for i,t in enumerate(NAMES):
            p='work/ex/%s/DM_%02d%s.TIM'%(D,i+1,s);d,o,a,P=load(p);H,W=a.shape;L=P@[.3,.59,.11]
            Q=lambda c:int(((P-np.array(c))**2).sum(1).argmin())
            back,edge,lo,hi,mid={'NAME1':((88,)*3,(72,)*3,(1,1,1,1),(200,)*3,(144,)*3),'NAME2':((96,0,0),(120,0,0),(1,1,2,2),(248,248,240),(192,144,120)),'NAME3':((48,56,104),(8,72,144),(0,0,2,2),(248,)*3,(144,)*3)}[D]
            ink=(a==Q(hi))|(L>L[Q(back)]+22)[a];ink[:2]=ink[-2:]=0;ink[:,:2]=ink[:,-2:]=0;y,x=np.where(ink);cy=(y.min()+y.max()+1)/2;cx=(x.min()+x.max()+1)/2
            a[:]=Q(edge);a[lo[0]:H-lo[2],lo[1]:W-lo[3]]=Q(back)         # 원본 17장의 중앙값으로 잰 바탕틀
            m,n=mask(t,W-5,H-4);h,w=m.shape;Y=int(round(cy-h/2));X=int(round(cx-w/2));X=min(max(X,2),W-3-w)
            if n!='9': a[Y:Y+h,X+1:X+w+1][m]=Q(mid)                    # 원본의 번진 획처럼 옆에 중간색
            a[Y:Y+h,X:X+w][m]=Q(hi)
            save(p,d,o,a)
            if not s: print(t,n,'원본 중심',cx,cy,'새 상자',X,Y,w,h)
    p='work/ex/ALLTIM/NEW_MAP.TIM';d,o,a,P=load(p);org=a.copy()
    # 지명판 : 바탕색이 넓게 이어진 사각형
    T={(364,14):'노토',(374,70):'가가 엣추',(540,62):'에치고',(279,117):'에치젠 와카사',(409,139):'히다',(565,142):'가이 시나노',(336,173):'미노',(191,197):'오미',(111,211):'야마시로',
       (43,221):'셋쓰 가와치',(287,230):'오와리',(375,241):'미카와',(607,238):'이즈',(498,265):'도토미 스루가',(165,276):'이가',(232,325):'이세 시마',(87,341):'야마토'}
    for (cx,cy),t in T.items():
        W=76 if ' ' in t else 44
        def ring(y,x,q=12):
            if y<0 or x<0: return -1
            r=a[y:y+20,x:x+W]
            if r.shape!=(20,W): return -1
            return ((r[0]==q).sum()+(r[-1]==q).sum()+(r[:,0]==q).sum()+(r[:,-1]==q).sum())/(2*W+40)
        bg=12;z,y0,x0=max((max(ring(y,x),ring(y,x,11)),y,x) for y in range(max(cy-20,0),cy+8) for x in range(cx-W//2-10,cx-W//2+11));y1=y0+19;x1=x0+W-1
        assert z>.9,(t,z)
        if ring(y0,x0,11)>.9: y0+=1;x0+=1;y1-=1;x1-=1      # 테두리는 남김
        inner=a[y0:y1+1,x0:x1+1];iy,ix=np.where(inner==4);icx=(ix.min()+ix.max()+1)/2;icy=(iy.min()+iy.max()+1)/2;fg=4
        inner[:]=12;m,n=mask(t,inner.shape[1]-3,inner.shape[0]-3,14 if len(t)==2 else 11);h,w=m.shape;Y=int(round(icy-h/2));X=int(round(icx-w/2));X=min(max(X,1),inner.shape[1]-2-w)
        for dy,dx,q in((1,1,6),(0,1,6),(1,0,6),(0,0,4)): inner[Y+dy:Y+dy+h,X+dx:X+dx+w][m]=q
        print(t,n,'판',x0,y0,x1-x0+1,y1-y0+1,'색',bg,fg,P[fg])
    save(p,d,o,a);Image.fromarray(P[a].astype('u1')).resize((1280,800),0).save('work/im/map2.png')
    S=Image.new('RGB',(6*170,9*68))
    for k in range(51):
        D,s=(('NAME1',''),('NAME2','A'),('NAME3','B'))[k//17];_,_,a,P=load('work/new/%s/DM_%02d%s.TIM'%(D,k%17+1,s));S.paste(Image.fromarray(P[a].astype('u1')).resize((168,66),0),(k%6*170,k//6*68))
    S.save('work/im/nm2.png')
