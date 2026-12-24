"""call.py 출력 [프레임=60] 대상[:a0[:a1[:a2]]][,주소=헥스…][@명령/명령…] … : cmd 상태에서 '이동할 곳이 없습니다' 창 대신 게임 함수를 직접 불러 촬영.
대상이 s<오프셋>이면 그 문구를 알림 창으로 표시. '%s' 등 인자는 임시값"""
import sys,os,json,struct;sys.path.insert(0,'tools')
from concurrent.futures import ThreadPoolExecutor as T
from emu import Emu
from PIL import Image,ImageDraw
from keystone import *
import queue
P=[int(x) for x in os.environ.get('PORTS','48620 48621 48622').split()];Q=queue.Queue();[Q.put(p) for p in P];ENC=json.load(open('work/enc.json',encoding='utf8'))
def asm(s,a): return bytes(Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN).asm('.set noreorder\n.set noat\n'+s,a)[0])
def go(j):
    k,s=j;p=Q.get();L=[]
    try:
        e=Emu(p);s,_,post=s.partition('@');tg,*w=s.split(',');z=tg.split(':');a=[int(x,16) for x in z[1:]]+[0]*3
        e(cmd='load',path=os.path.abspath('work/s/cmd.st'));e.run(3)
        if z[0][0] in 'sm':
            r=e.read(0x801f8000,0x6000);b=bytes.fromhex(ENC[z[0][1:]][1]);i=r.find(b+b'\0');assert i>=0,z[0];a=[0x801f8000+i,0,0];t=0x80031d7c
            if z[0][0]=='m': a=[0x80108fe8,a[0],0];t=0x8003014c
        else: t=int(z[0],16)
        o=e.read(0x80031d7c,8);v0,v1=struct.unpack('<2I',o)
        c=asm(f'''lui $t8,0x8003
ori $t8,$t8,0x1d7c
lui $t9,{v0>>16}
ori $t9,$t9,{v0&0xffff}
sw $t9,0($t8)
lui $t9,{v1>>16}
ori $t9,$t9,{v1&0xffff}
sw $t9,4($t8)
lui $a0,{a[0]>>16}
ori $a0,$a0,{a[0]&0xffff}
lui $a1,{a[1]>>16}
ori $a1,$a1,{a[1]&0xffff}
lui $a2,{a[2]>>16}
ori $a2,$a2,{a[2]&0xffff}
lui $t9,{t>>16}
ori $t9,$t9,{t&0xffff}
jr $t9
move $a3,$zero''',0x80190000)
        e(cmd='write',addr='80190000',hex=c.hex());e.tap('a',4,40)
        for q in w: x,h=q.split('=');e(cmd='write',addr=x,hex=h)
        e(cmd='write',addr='80031d7c',hex=struct.pack('<2I',0x08000000|(0x190000>>2),0).hex())
        e.tap('a',4,45)
        f=os.path.abspath('work/s/_c%d.png'%p)
        def sh(n): e.shot(f);L.append((n,Image.open(f).convert('RGB').resize((350,240),Image.LANCZOS)))
        sh(z[0]+' '+(ENC.get(z[0][1:],[''])[0] if 0 else ''))
        for q in filter(None,post.split('/')):
            b,_,n=q.partition(':')
            if b=='run': e.run(int(n))
            else: e.tap(b,4,int(n or 60))
            sh(q)
    except Exception as x: print(s,repr(x))
    finally: Q.put(p)
    return L
with T(3) as x: R=list(x.map(go,enumerate(sys.argv[2:])))
L=[('%d %s'%(i,n),im) for i,r in enumerate(R) for n,im in r];C=5
M=Image.new('RGB',(C*352,max(1,-(-len(L)//C))*242));D=ImageDraw.Draw(M)
for k,(n,i) in enumerate(L): M.paste(i,(k%C*352,k//C*242));D.text((k%C*352+2,k//C*242),n,fill=(255,255,0))
M.save('work/im/%s.png'%sys.argv[1]);print(len(L))
