"""par.py 출력 명령… : p.py와 같은 명령을 load: 기준으로 잘라 에뮬 6개(46840~46845)에 병렬 실행, 장면을 순서대로 모음.  par.py start|stop"""
import sys,os,subprocess;sys.path.insert(0,'tools')
from concurrent.futures import ThreadPoolExecutor as T
P=[int(x) for x in os.environ.get('PORTS','48620 48621 48622 48623 48624 48625').split()];N=len(P);import boot
if sys.argv[1]=='start':
    with T(N) as x: list(x.map(lambda p:(boot.stop(p),boot.start('Nobunaga no Yabou - Returns (Korean).cue',p)),P))
    sys.exit()
if sys.argv[1]=='stop': [boot.stop(p) for p in P];sys.exit()
from emu import Emu
from PIL import Image,ImageDraw
import numpy as np,threading,queue
S=[]
for a in sys.argv[2:]:
    if a.lstrip('-').startswith('load:') or not S: S.append([])
    S[-1].append(a)
Q=queue.Queue();[Q.put(p) for p in P]
def go(seg):
    p=Q.get()
    try:
        e=Emu(p);L=[];last=None;t=os.path.abspath('work/s/_q%d.png'%p)
        for a in seg:
            q=a[0]=='-';a=a.lstrip('-');n=1
            if '*' in a: a,n=a.split('*');n=int(n)
            for k in range(n):
                z=a.split(':')
                if z[0]=='run': e.run(int(z[1]))
                elif z[0] in('save','load'): e(cmd=z[0],path=os.path.abspath('work/s/%s.st'%z[1]));e.run(2);q=1
                elif z[0]=='card': e.ev("b=open(r'%s','rb').read();C.memmove(core.retro_get_memory_data(0),b,len(b))"%os.path.abspath('work/s/card_%s.bin'%z[1]))
                elif z[0]=='hold': e(cmd='tap',btn=z[1],frames=int(z[2]),run=int(z[2])+3)
                elif z[0]=='ram': open('work/s/%s.ram'%z[1],'wb').write(e.read(0x80000000,0x200000));q=1
                elif z[0]=='w': e(cmd='write',addr=z[1],hex=z[2]);q=1
                else: e.tap(z[0],4,int(z[1]) if len(z)>1 else 60)
                if q: continue
                e.shot(t);i=Image.open(t).convert('RGB').resize((350,240));v=np.asarray(i,int)
                if last is not None and np.abs(v-last).mean()<.25: continue
                last=v;L.append((a,i))
        return L
    finally: Q.put(p)
with T(N) as x: R=list(x.map(go,S))
L=[('%d-%d %s'%(s,k,a),i) for s,r in enumerate(R) for k,(a,i) in enumerate(r)]
C=5;M=Image.new('RGB',(C*352,max(1,-(-len(L)//C))*242));D=ImageDraw.Draw(M)
for k,(a,i) in enumerate(L): M.paste(i,(k%C*352,k//C*242));D.text((k%C*352+2,k//C*242),a,fill=(255,255,0))
M.save('work/im/%s.png'%sys.argv[1]);print(len(L))
