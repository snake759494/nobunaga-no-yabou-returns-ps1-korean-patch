"""p.py 포트 출력 명령… : 버튼[:대기]마다 찍어 모음. 앞에 - 붙이면 안 찍음. load:/save:/run: 지원, 버튼*N 반복. 바뀐 화면만 남김"""
import sys,os;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image,ImageDraw
import numpy as np
e=Emu(int(sys.argv[1]));o=sys.argv[2];L=[];last=None;t=os.path.abspath('work/s/_p%s.png'%sys.argv[1])
def step(a):
    p=a.split(':')
    if p[0]=='run': e.run(int(p[1]))
    elif p[0] in('save','load'): e(cmd=p[0],path=os.path.abspath('work/s/%s.st'%p[1]));e.run(2)
    elif p[0]=='card': e.ev("b=open(r'%s','rb').read();C.memmove(core.retro_get_memory_data(0),b,len(b))"%os.path.abspath('work/s/card_%s.bin'%p[1]))
    elif p[0]=='hold': e(cmd='tap',btn=p[1],frames=int(p[2]),run=int(p[2])+3)
    elif p[0]=='ram': open('work/s/%s.ram'%p[1],'wb').write(e.read(0x80000000,0x200000))
    elif p[0]=='w': e(cmd='write',addr=p[1],hex=p[2])
    else: e.tap(p[0],4,int(p[1]) if len(p)>1 else 60)
for a in sys.argv[3:]:
    q=a[0]=='-';a=a.lstrip('-');n=1
    if '*' in a: a,n=a.split('*');n=int(n)
    for k in range(n):
        try: step(a)
        except RuntimeError as x: print(a,x);continue
        if q or a.startswith('save'): continue
        e.shot(t);i=Image.open(t).convert('RGB');v=np.asarray(i.resize((350,240)),int)
        if last is not None and np.abs(v-last).mean()<.25: continue
        last=v;L.append((a,i.resize((350,240)) if i.width>400 else i))
C=5;M=Image.new('RGB',(C*352,max(1,-(-len(L)//C))*242));D=ImageDraw.Draw(M)
for k,(a,i) in enumerate(L): M.paste(i,(k%C*352,k//C*242));D.text((k%C*352+2,k//C*242),'%d %s'%(k,a),fill=(255,255,0))
M.save('work/im/%s.png'%o);print(len(L))
