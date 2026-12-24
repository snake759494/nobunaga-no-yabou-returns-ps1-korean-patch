"""moviek.py [-p] [이름…] : 동영상 글자 한글화 → work/mov/<이름>.pkl [(섹터 상대번호, 2352바이트)]. -p 간격 : 미리보기만"""
import sys,os,pickle,struct;sys.path.insert(0,'tools')
import numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw
from scipy.ndimage import binary_dilation
import movsub2 as M,mdec as MD,mdecimg as MI,iso0,kimg
from movsub2 import requant,bits as nbits
PAY=M.PAY;W={n.split('/')[-1][:-4]:(l,s//2048) for n,l,s in iso0.Disc(iso0.src()).walk() if n.endswith('.STR')}
def L(a): return a.astype(float)@[.299,.587,.114]
def flist(n):
    with open(iso0.src(),'rb') as f: return list(M.frame_sectors(f,*W[n]))
def cap(img,t,y,f='14',al=1.,x=160,gap=1,edge=1):
    """작은 갈무리 자막 : y = 글자 윗줄"""
    if al<=0: return img
    m=kimg.bits(t,kimg.G%f,{'14':15,'11':12,'9':10}[f],gap);g=kimg.place((240,320),m,x-m.shape[1]//2,y)
    o=kimg.mix(img,binary_dilation(g>0,np.ones((2*edge+1,)*2))*al,(6,6,6));return kimg.mix(o,g*al,(250,250,250))
def hist(img,fi):
    """역사 시뮬레이션 게임 : 검은 바탕의 원본 글자를 같은 밝기로 바꿈"""
    l=L(img)[95:150,40:290]
    wh=np.percentile(l,99.5)
    if wh<12: return img
    o=img.copy();o[95:150,16:304]=0;m=kimg.bits('역사 시뮬레이션 게임',kimg.G%'14',15,4)
    return kimg.mix(o,kimg.place((240,320),m,160-m.shape[1]//2,122-m.shape[0]//2)*1.,(wh,)*3)
def title(img,fi):
    return cap(img,'노부나가의 야망 리턴즈',2,'11',TA(fi),x=226)
def TA(fi): return 1.
def op(img,fi): return cap(img,'노부나가의 야망 리턴즈',YT,'11',np.clip((fi-OT)/10,0,1),x=XT)
OT=250;YT=13;XT=238
def push(img,fi): return cap(img,'노부나가의 야망 리턴즈',YT,'11',1.,x=XT)
POEM=[(165,245,'인간 오십 년, 천계의 시간에 견주면'),(245,315,'덧없는 꿈과 환상 같도다.'),(315,398,'한 번 생을 받아 멸하지 않을 자 있으랴.')]
def hai(img,fi):
    for a,b,t in POEM:
        if a<=fi<b: img=cap(img,t,220,'14',min(np.clip((fi-a)/8,0,1),np.clip((b-fi)/8,0,1)),edge=2)
    return img
def sho(img,fi): return cap(img,'완',216,'14',np.clip((fi-SH)/8,0,1)*np.clip(L(img)[60:180,100:200].max()/250,0,1))
SH=425
JOB={'REKISHIJ':(hist,range(147,222)),'OPENING':(op,range(OT,762)),'PUSH_ST':(push,range(0,400)),'HAIBOKU':(hai,range(165,398)),'SHOURI':(sho,range(SH,520))}
def enc(a):
    name,fi,(secs,h,bs)=a;w,H=h['w'],h['h'];mw,mh=(w+15)//16,(H+15)//16
    hd,bl=MD.decode_frame(bs,mw*mh*6);q=hd['qscale'];img=MI.decode_image(bl,w,H,q).astype(float)
    if H<240: img=np.pad(img,((0,240-H),(0,0),(0,0)))
    comp=np.clip(JOB[name][0](img,fi),0,255).astype(np.uint8);pad=np.zeros((mh*16,mw*16,3),np.uint8);pad[:H,:w]=comp[:H];org=np.zeros_like(pad);org[:H,:w]=img[:H].clip(0,255).astype(np.uint8)
    ts={}
    for mx in range(mw):
        for my in range(mh):
            s=np.s_[my*16:my*16+16,mx*16:mx*16+16]
            if np.abs(pad[s].astype(int)-org[s]).max()>3: ts[(mx*mh+my)*6]=pad[s]
    if not ts: return name,fi,None,None,q,q,comp
    B=len(secs)*PAY*8-200
    def make(q2,td,tc):
        o=[requant(x,q,q2) for x in bl]
        for i,p in ts.items(): o[i:i+6]=MI.encode_macroblock(p,q2,td,tc)
        return o
    for td,tc in((0,64),(0,36),(1,24)):
        for q2 in range(max(q,1),min(q*3+6,62)):
            o=make(q2,td,tc)
            if nbits(o)<=B: break
        else: continue
        r=MD.encode_blocks(o,q2,hd.get('version',hd.get('ver',2)))
        if len(r)<=len(secs)*PAY: return name,fi,secs,r,q,q2,comp
    return name,fi,secs,None,q,0,comp
def pack(R,l0):
    out=[]
    with open(iso0.src(),'rb') as f:
        for r in R:
            secs,nb=r[2],r[3]
            if not nb: continue
            for k,s in enumerate(secs):
                f.seek((l0+s)*2352);n=bytearray(f.read(2352));assert n[24:28]==bytes([0x60,1,1,0x80])
                c=nb[k*PAY:k*PAY+PAY];n[56:56+PAY]=c+bytes(PAY-len(c));struct.pack_into('<I',n,36,len(nb)+3&~3);n[44:52]=nb[:8];out.append((s,bytes(n)))
    return out
if __name__=='__main__':
    A=sys.argv[1:];sp=0
    if A and A[0]=='-p': sp=int(A[1]);A=A[2:]
    with Pool(10) as P:
        for n in A or JOB:
            F=flist(n);J=[(n,i,F[i]) for i in JOB[n][1] if i<len(F)]
            if sp: J=J[::sp]
            R=P.map(enc,J,chunksize=2)
            print(n,'전체',len(F),'처리',len(R),'실패',[r[1] for r in R if r[2] and r[3] is None],'q 증가',max(r[5]-r[4] for r in R),flush=True)
            if not sp: pickle.dump(pack(R,W[n][0]),open('work/mov/%s.pkl'%n,'wb'))
            else:
                S=Image.new('RGB',(320*5,-(-len(R)//5)*240))
                for k,r in enumerate(R): I=Image.fromarray(r[6]);ImageDraw.Draw(I).text((0,0),str(r[1]),(255,255,0));S.paste(I,(k%5*320,k//5*240))
                S.save('work/im/mv_%s.png'%n)
