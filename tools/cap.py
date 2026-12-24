"""cap.py : 배포용 촬영(work/repo/docs/images). 'fn:주소:a0:a1'은 게임 함수를 직접 부름"""
import sys,os,struct,queue;sys.path.insert(0,'tools')
from concurrent.futures import ThreadPoolExecutor as T
from emu import Emu
from keystone import *
from PIL import Image,ImageDraw
O='work/repo/docs/images';os.makedirs(O,exist_ok=True)
U='left:15 left:15 up:15 '
J=['load:title run:60 shot:01_title start:100 run:200 a:100 a:100 a:60 a:60 a:60 run:60 shot:02_menu a:60 a:60 a:60 a:60 a:60 a:60 a:60 a:60 a:60 a:60 a:60 a:60 a:80 a:80 shot:03_ability',
 'load:cmd shot:04_map load:rich a:60 shot:05_command down:15 a:60 shot:06_war load:rich a:60 down:15 down:15 a:60 a:60 shot:07_ally',
 'load:cmd right:20 right:20 right:20 a:60 a:60 a:60 shot:08_info load:cmd right:20 right:20 right:20 a:60 down:30 a:60 down:20 down:20 a:60 shot:09_compare',
 'load:rich right:20 a:60 down:15 a:60 a:60 a:60 '+U+'a:60 '+U+'a:60 right:20 right:20 a:60 shot:10_effect load:cmd fn:800266b8:0:0 run:60 shot:11_disaster',
 'load:war a:60 a:60 a:60 a:60 a:60 a:60 shot:12_battle load:wcmd right:20 right:20 a:60 shot:13_surrender',
 'load:k_ok run:400 down:40 a:180 a:60 shot:14_load load:cmd fn:80028aa4:0:0 run:60 shot:15_win',
 'load:cmd w:8005cf52:0100 w:8005cf50:0100 fn:8001b850:0:0 run:60 a:100 run:900 run:200 shot:16_movie']
P=range(48620,48623);Q=queue.Queue();[Q.put(p) for p in P]
def go(j):
    p=Q.get();e=Emu(p)
    for a in j.split():
        z=a.split(':')
        if z[0]=='load': e(cmd='load',path=os.path.abspath('work/s/%s.st'%z[1]));e.run(5)
        elif z[0]=='run': e.run(int(z[1]))
        elif z[0]=='w': e(cmd='write',addr=z[1],hex=z[2])
        elif z[0]=='fn':
            v=struct.unpack('<2I',e.read(0x80031d7c,8));t=int(z[1],16);li=lambda r,x:f'lui {r},{x>>16}\nori {r},{r},{x&0xffff}\n'
            s='.set noreorder\n.set noat\n'+li('$t8',0x80031d7c)+li('$t9',v[0])+'sw $t9,0($t8)\n'+li('$t9',v[1])+'sw $t9,4($t8)\n'+li('$a0',int(z[2]))+li('$a1',int(z[3]))+li('$t9',t)+'jr $t9\nnop'
            e(cmd='write',addr='80190000',hex=bytes(Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN).asm(s,0x80190000)[0]).hex());e.tap('a',4,40)
            e(cmd='write',addr='80031d7c',hex=struct.pack('<2I',0x08000000|(0x190000>>2),0).hex());e.tap('a',4,45)
        elif z[0]=='shot':
            f=os.path.abspath('%s/%s.png'%(O,z[1]));e.shot(f);i=Image.open(f).convert('RGB')
            if i.width==700: i=i.crop((30,0,670,480))
            elif i.width==350: i=i.crop((15,0,335,240)).resize((640,480),0)
            i.save(f,optimize=True)
        else: e.tap(z[0],4,int(z[1]))
    Q.put(p)
with T(3) as x: list(x.map(go,J))
L=sorted(os.listdir(O));M=Image.new('RGB',(5*322,-(-len(L)//5)*242));D=ImageDraw.Draw(M)
for k,n in enumerate(L):
    i=Image.open(O+'/'+n);print(n,i.size);M.paste(i.resize((320,240)),(k%5*322,k//5*242));D.text((k%5*322,k//5*242),n,fill=(255,255,0))
M.save('work/im/cap.png')
