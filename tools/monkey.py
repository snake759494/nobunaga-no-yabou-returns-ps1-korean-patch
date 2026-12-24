"""monkey.py 초 상태…  : 여섯 에뮬이 무작위로 조작하며 글자 출력 추적으로 새 문구가 나올 때마다 촬영.
본 문구는 work/seen.json, 화면은 work/seen/<오프셋>.png"""
import sys,os,json,struct,random,time,threading;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image
from keystone import *
ks=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN)
T=float(sys.argv[1]);ST=[a for a in sys.argv[2:] if '=' not in a];OPT=dict(a.split('=') for a in sys.argv[2:] if '=' in a)
P=[int(x) for x in os.environ.get('PORTS','48620 48621 48622').split()]
if 'port' not in OPT:
    import subprocess
    for q in [subprocess.Popen([sys.executable]+sys.argv+['port=%d'%p]) for p in P]: q.wait()
    S={}
    for p in P:
        f='work/_seen%d.json'%p;S.update(json.load(open(f)));os.remove(f)
    E=json.load(open('work/enc.json',encoding='utf8'));json.dump(S,open('work/seen.json','w'));print('본',len(S))
    if OPT.get('l'):
        for k,v in E.items():
            if k not in S: print(k,v[0])
    sys.exit()
P=[int(OPT['port'])];os.makedirs('work/seen',exist_ok=True)
ENC=json.load(open('work/enc.json',encoding='utf8'));SEEN=json.load(open('work/seen.json')) if os.path.exists('work/seen.json') else {}
def chunks(h):
    b=bytes.fromhex(h);o=[];i=0;c=b''
    while i<len(b):
        if b[i]>=0x81 and i+1<len(b): c+=b[i:i+2];i+=2
        else:
            if c:o.append(c)
            c=b'';i+=1
    if c:o.append(c)
    return o
PAT={k:chunks(v[1]) for k,v in ENC.items()};PAT={k:v for k,v in PAT.items() if v}
src='''.set noreorder
.set noat
lui $t8,0x8018
lw $t9,0($t8)
nop
andi $t9,$t9,0x7ff8
addu $t9,$t9,$t8
sh $a0,16($t9)
lw $t9,0($t8)
nop
addiu $t9,$t9,8
sw $t9,0($t8)
j 0x801f8000
nop'''
HK=bytes(ks.asm(src,0x80190000)[0]).hex();lock=threading.Lock();t0=time.time();NEW=[]
import numpy as np
def go(p):
    e=Emu(p);R=random.Random(p*1000+int(time.time()));shot=os.path.abspath('work/s/_m%d.png'%p)
    def hook():
        e(cmd='write',addr='80180000',hex='00'*16);e(cmd='write',addr='80190000',hex=HK);e(cmd='write',addr='8002375c',hex=struct.pack('<2I',0x08000000|(0x190000>>2),0).hex())
    def menu():
        if OPT.get('g'):
            for i in range(R.randrange(3)): e.tap('right',4,15)
            e.tap('a',4,30)
            for i in range(R.randrange(6)): e.tap('down',4,12)
            e.tap('a',4,40)
    def load(): e(cmd='load',path=os.path.abspath('work/s/%s.st'%R.choice(ST)));e.run(2);hook();menu();return b'',0
    cheat=OPT.get('w','');buf,pos=load();steps=0;lastimg=None;same=0
    while time.time()-t0<T:
        steps+=1
        for c in filter(None,cheat.split(',')):
            a,h=c.split(':');e(cmd='write',addr=a,hex=h)
        r=R.random();b='a' if r<float(OPT.get('a',.5)) else R.choice(['up','down','left','right','up','down','left','right','b'])
        e.tap(b,4,22)
        n,=struct.unpack('<I',e.read(0x80180000,4))
        if n!=pos:
            d=e.read(0x80180010,0x8000);s=b''
            for i in range(max(pos,n-0x7ff8),n,8): s+=d[i&0x7ff8:(i&0x7ff8)+2][::-1]
            pos=n;cut=len(buf);buf=(buf+s)[-1200:];got=[]
            for k,ch in PAT.items():
                if k in SEEN: continue
                q=max(0,len(buf)-len(s)-sum(map(len,ch))*2);ok=1
                for c in ch:
                    q=buf.find(c,q)
                    if q<0: ok=0;break
                    q+=len(c)
                if ok: got.append(k)
            if got:
                with lock:
                    got=[k for k in got if k not in SEEN]
                    for k in got: SEEN[k]=1;NEW.append(k)
                if got:
                    e.run(6);e.shot(shot);Image.open(shot).convert('RGB').save('work/seen/%s.png'%got[0].replace(':','_'))
                    if len(got)>1: json.dump(got,open('work/seen/%s.txt'%got[0].replace(':','_'),'w'))
        if steps%int(OPT.get('n',250))==0: buf,pos=load()
Z=[threading.Thread(target=go,args=(p,)) for p in P];[z.start() for z in Z];[z.join() for z in Z]
json.dump(SEEN,open('work/_seen%d.json'%P[0],'w'));OPT.pop('l',0);0 and print('새',len(NEW),'본',len(SEEN),'/',len(PAT))
if OPT.get('l'):
    for k,v in ENC.items():
        if k in PAT and k not in SEEN: print(k,v[0])
