"""chk.py : 원본↔한글판 비교. 바뀐 섹터 수, 바뀐 섹터의 EDC/ECC 재계산 일치, work/new 파일이 디스크에 들어갔는지"""
import sys,os,glob;sys.path.insert(0,'tools')
import numpy as np,iso0,isow
S=iso0.src();K=S.replace('Japan','Korean')
assert os.path.getsize(S)==os.path.getsize(K);N=os.path.getsize(S)//2352
a=np.memmap(S,np.uint8,'r').reshape(N,2352);b=np.memmap(K,np.uint8,'r').reshape(N,2352)
ch=np.concatenate([i+np.where((a[i:i+4096]!=b[i:i+4096]).any(1))[0] for i in range(0,N,4096)])
print('섹터',N,'바뀜',len(ch));bad=0
from concurrent.futures import ThreadPoolExecutor
def one(i):
    x=np.array(b[ch[i:i+512]]);y=np.array(a[ch[i:i+512]]);assert (x[:,:16]==y[:,:16]).all()
    return int((isow.fix(x.copy())!=x).any(1).sum())
with ThreadPoolExecutor(6) as t: bad=sum(t.map(one,range(0,len(ch),512)))
print('EDC/ECC 불일치',bad)
W={n:(l,z) for n,l,z in iso0.Disc(S).walk()};V={n:(l,z) for n,l,z in iso0.Disc(K).walk()}
assert W.keys()==V.keys()
G=lambda a,e:a[e[0]:e[0]+-(-e[1]//2048)]
R=set();diff=[]
for n in W:
    R|=set(range(V[n][0],V[n][0]+max(1,-(-V[n][1]//2048))))
    x,y=G(a,W[n]),G(b,V[n]);same=W[n][1]==V[n][1] and bool((x[:,24:2072]==y[:,24:2072]).all());
    if not same or W[n]!=V[n]: diff.append((n,'이동만' if same else '내용 바뀜',W[n],V[n]))
print(*diff,sep='\n');print('파일 밖에서 바뀐 섹터',[int(c) for c in ch if int(c) not in R])
o=sorted((v[0],v[0]+-(-v[1]//2048),n) for n,v in V.items());print('파일 겹침',[(p,q) for p,q in zip(o,o[1:]) if p[1]>q[0]])
for r,d,fs in os.walk('work/new'):
    for n in fs:
        l,z=V['/'+os.path.relpath(os.path.join(r,n),'work/new').replace('\\','/')];q=b[l:l+-(-z//2048),24:2072].tobytes()[:z]
        if q!=open(os.path.join(r,n),'rb').read(): print('다름',n)
