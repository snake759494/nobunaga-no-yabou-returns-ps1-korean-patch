"""build.py : 번역(work/tr) → work/new/SLPS_004.23 (글꼴·문자열·코드 블록을 뒤에 붙이고 시작할 때 0x801F8000으로 복사)
-w : 폭 검사"""
import sys,re,struct,os;sys.path.insert(0,'tools')
import numpy as np,dz,txt,stk
from kofont import glyph
from PIL import Image,ImageDraw,ImageFont
from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS32,KS_MODE_LITTLE_ENDIAN
B=dz.B;src=dz.d;D=bytearray(src);ks=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN)
def asm(s,a): return bytes(ks.asm('.set noreorder\n.set noat\n'+s,a)[0])
HI=0x801F8000;ADD=18*2048;APP=0x80078800   # 덧붙인 자료가 처음 올라오는 곳
w32=lambda o:struct.unpack_from('<I',D,o)[0]
def p32(o,v): struct.pack_into('<I',D,o,v&0xffffffff)
# ---- 번역 읽기
M={};S={}
for l in open('work/tr/main.txt',encoding='utf8'):
    l=l.rstrip('\n')
    if l: k,v=l.split('|',1);M[int(k,16)]=v
for l in open('work/tr/stack.txt',encoding='utf8'):
    l=l.rstrip('\n')
    if l: k,v=l.split('|',1);f,o=k.split(':');S[int(f,16),int(o,16)]=v
# ---- 글자 배정 : 완성형 한글 + 짜 맞춘 칸
G=[];code={}
def pack(a):
    b=bytearray()
    for r in range(15): b+=sum(1<<(15-x) for x in range(16) if a[r,x]).to_bytes(2,'big')
    return bytes(b)
small=set()   # 9픽셀 이하 이름표 칸 : 창에서도 굵게 하지 않음
def new(g):
    if g in G: i=G.index(g)
    else: i=len(G);G.append(g)
    return bytes([0x88+i//188,(0x40+i%188)+(i%188>=63)])
_F={}
def font(n):
    s={14:15,11:12,9:10,7:8}[n]
    return _F.setdefault(n,ImageFont.truetype('tools/Galmuri%d.ttf'%n,s)),s
def tile(t,cells):
    """cells*8 픽셀 안에 갈무리 원래 크기로 짠 이름표"""
    W=cells*8
    for n in(14,11,9,7):
        F,s=font(n);sp={14:8,11:5,9:4,7:3}[n];xs=[];x=0
        for c in t:
            if c==' ': x+=sp;continue
            xs.append((c,x));x+=s
        im=Image.new('L',(W+64,24),0);d=ImageDraw.Draw(im);d.fontmode='1'
        for c,x in xs: d.text((x+16,2),c,font=F,fill=255)
        a=np.array(im)>0;q=np.where(a.any(0))[0];w=q[-1]-q[0]+1
        if w>W:
            over=w-W;k=len(xs)-1
            if over>k: continue       # 글자 사이를 1픽셀씩만 좁힘(글자 모양은 그대로)
            im=Image.new('L',(W+64,24),0);d=ImageDraw.Draw(im);d.fontmode='1'
            for i,(c,x) in enumerate(xs): d.text((x+16-min(over,i),2),c,font=F,fill=255)
            a=np.array(im)>0;q=np.where(a.any(0))[0];w=q[-1]-q[0]+1
        y=np.where(a.any(1))[0];h=y[-1]-y[0]+1
        o=np.zeros((15,W),bool);X=(W-w)//2;Y=(15-h+1)//2;o[Y:Y+h,X:X+w]=a[y[0]:y[-1]+1,q[0]:q[-1]+1]
        T=[pack(o[:,i:i+16]) for i in range(0,W,16)]
        if n<=9: small.update(T)
        return b''.join(new(x) for x in T),n
    raise SystemExit('이름표 넘침 '+t)
TL={}
def enc(s):
    o=bytearray();i=0
    while i<len(s):
        c=s[i]
        if c=='{':
            j=s.index('}',i);t,n=s[i+1:j].rsplit(':',1);b,f=tile(t,int(n));TL[t]=f;o+=b;i=j+1;continue
        i+=1
        if c=='|': o.append(10)
        elif c<='~': o.append(ord(c))
        elif '가'<=c<='힣':
            if c not in code: code[c]=new(pack(glyph(c)))
            o+=code[c]
        else: o+=c.replace('·','・').encode('cp932')
    return bytes(o)
# ---- 블록 배치 : [코드][문자열][글꼴]
O,R=txt.rows();blk=bytearray(0x240);at={}
def put(b,al=4):
    while len(blk)%al: blk.append(0)
    if b not in at: at[b]=len(blk)+HI;blk.extend(b)
    return at[b]
msg=[];LUI={}
for o,t in M.items():
    assert o in O,hex(o);b=enc(t);old=O[o][0]
    if re.findall(rb'%-?\d*[a-z]',old)!=re.findall(rb'%-?\d*[a-z]',b.replace(b'%%',b'')): msg.append(('서식 다름',hex(o),t))
    na=put(b+b'\0')
    for r in R[o]:
        if r[0]=='w':
            # 코드 영역의 우연한 값 제외
            if 0x4c00<=r[1]<0x4c000: msg.append(('코드 속 값?',hex(o),hex(r[1])));continue
            p32(r[1],na);continue
        _,a,l,op=r;x=w32(a);assert op==9,(hex(o),op)
        if l==0: msg.append(('gp 참조',hex(o),hex(a)))
        lo=na&0xffff;hi=(na+0x8000)>>16
        if l: LUI.setdefault(l,set()).add(hi);p32(l,w32(l)&0xffff0000|hi);p32(a,x&0xffff0000|lo)
        else:
            raise SystemExit('gp 참조 %x'%o)
for l,h in LUI.items(): assert len(h)==1,hex(l)
# 같은 lui를 번역 안 한 주소가 함께 쓰는지
use={}
for a,op,v,l in dz.scan():
    if l: use.setdefault(l-B,set()).add(v-B)
for l in LUI:
    bad=[hex(v) for v in use.get(l,()) if v not in M]
    if bad: msg.append(('lui 공유',hex(l),bad))
# ---- 스택 문자열 : addiu rX,sp,off → lw rX,표(gp)
GP=0x800780cc;PT=0x688dc;pn=0
for o in range(0x688dc,0x689bc): D[o]=0        # 옛 이름 자리(번역되어 비었음)
rows={(f,o):(t,sb,u) for f,o,t,sb,u in stk.scan() if t}
for (f,o),t in S.items():
    old,sb,u=rows[f,o]
    if (f,o)==(0x800267e0,0x3a0): b=b''.join(enc(x).ljust(8,b'\0') for x in t.split('/'))
    elif '/' in t:
        n={(0x80030dec,0x28):3,(0x80033108,0x40):0x14}[f,o];p=[enc(x) for x in t.split('/')];assert all(len(x)<n for x in p),p
        b=b''.join(x.ljust(n,b'\0') for x in p)
    else: b=enc(t)+b'\0'
    na=put(b);p=PT+4*pn;pn+=1;assert p<0x689bc;p32(p,na)
    assert u,(hex(f),hex(o))
    for a,r in u: p32(a-B,0x8f800000|r<<16|((p+B-GP)&0xffff))
# 계절 표 간격 3 → 8, lw 지연 칸 확보
p32(0x80026880-B,struct.unpack('<I',asm('sll $a3,$v0,3',0))[0]);p32(0x80026884-B,0)
x=w32(0x80030e68-B);p32(0x80030e68-B,w32(0x80030e6c-B));p32(0x80030e6c-B,x)
# ---- 글꼴과 코드
while len(blk)%4: blk.append(0)
FONT=len(blk)+HI
for g in G: blk+=g
FLAG=len(blk)+HI;blk+=bytes(g in small for g in G)
assert len(blk)<=0x7000 and len(blk)+0x80<=ADD,hex(len(blk))
hl=lambda a:((a+0x8000)>>16&0xffff,((a&0xffff)^0x8000)-0x8000)
h,l=hl(FONT);fh,fl=hl(FLAG)
c=asm(f'''addiu $sp,$sp,-0x18
sw $ra,0x14($sp)
sw $s0,0x10($sp)
move $s0,$a1
andi $a0,$a0,0xffff
srl $v0,$a0,8
addiu $v0,$v0,-0x88
sltiu $v1,$v0,4
beqz $v1,krom
andi $v1,$a0,0xff
sltiu $t0,$v1,0x80
xori $t0,$t0,1
subu $v1,$v1,$t0
addiu $v1,$v1,-0x40
ori $t0,$zero,188
mult $v0,$t0
mflo $v0
addu $v0,$v0,$v1
lui $t0,0x{fh:x}
addu $t0,$t0,$v0
lbu $t0,{fl}($t0)
nop
sb $t0,0x3c($s0)
sll $v1,$v0,5
sll $v0,$v0,1
subu $v0,$v1,$v0
lui $a1,0x{h:x}
addiu $a1,$a1,{l}
b copy
addu $a1,$a1,$v0
krom: jal 0x8003d468
sb $zero,0x3c($s0)
addiu $v1,$zero,-1
beq $v0,$v1,out
move $a1,$v0
copy: move $a0,$s0
jal 0x8003d5e8
ori $a2,$zero,0x1e
sb $zero,0x3d($s0)
out: lw $ra,0x14($sp)
lw $s0,0x10($sp)
jr $ra
addiu $sp,$sp,0x18
''',HI);assert len(c)<=0x100;blk[:len(c)]=c
D[0x8002375c-B:0x8002375c-B+8]=asm('j 0x%x\nnop'%HI,0x8002375c)
# ---- 굵기 : 원본은 창 글자를 오른쪽·아래로 겹쳐 그려 한글 획 사이가 메워짐 → 1픽셀 틈은 남기고 굵게
def ld(r,o): return f'''lbu {r},0x{o:x}($t0)
nop
sll {r},{r},8
lbu $t7,0x{o+1:x}($t0)
nop
or {r},{r},$t7
'''
def body(w):
    n=2 if w else 1
    g=lambda r,o: ld(r,o) if w else f'lbu {r},0x{o:x}($t0)\nnop\nsll {r},{r},8\n'
    p='srl $t7,$t1,8\nsb $t7,0($t0)\n'+('sb $t1,1($t0)\n' if w else '')
    return f'''move $t0,$a0
ori $t9,$zero,16
h{n}: {g('$t1',0)}srl $t3,$t1,1
sll $t4,$t1,1
nor $t4,$t4,$zero
and $t3,$t3,$t4
or $t1,$t1,$t3
{p}addiu $t9,$t9,-1
bnez $t9,h{n}
addiu $t0,$t0,{n}
move $t0,$a0
ori $t9,$zero,16
move $t5,$zero
{g('$t6',0)}v{n}: {g('$t2',n)}nor $t4,$t2,$zero
and $t4,$t4,$t5
or $t1,$t6,$t4
{p}move $t5,$t6
move $t6,$t2
addiu $t9,$t9,-1
bnez $t9,v{n}
addiu $t0,$t0,{n}
jr $ra
nop
'''
BOLD=HI+0xc0;assert len(c)<=0xc0
c=asm('lbu $v0,0x3c($a0)\nnop\nbeqz $v0,go\nnop\njr $ra\nnop\ngo: beqz $a2,narrow\nnop\n'+body(1)+'narrow: '+body(0),BOLD)
assert len(c)<=0x240-0xc0,hex(len(c));blk[0xc0:0xc0+len(c)]=c
c=asm(f'jal 0x{BOLD:x}\nmove $s3,$a2'+'\nnop'*7,0x80023bbc);assert len(c)==0x24;D[0x80023bbc-B:0x80023be0-B]=c
# ---- 시작 코드 : 덧붙인 블록을 높은 메모리로 복사하고 원래 시작점으로
n=(len(blk)+3)//4*4;ent=APP
sh,sl=hl(APP+0x40);dh,dl=hl(HI)
stub=asm(f'''lui $t0,0x{sh:x}
addiu $t0,$t0,{sl}
lui $t1,0x{dh:x}
addiu $t1,$t1,{dl}
ori $t2,$zero,0x{n:x}
lp: lw $t3,0($t0)
addiu $t0,$t0,4
sw $t3,0($t1)
addiu $t2,$t2,-4
bgtz $t2,lp
addiu $t1,$t1,4
j 0x80014430
nop''',APP);assert len(stub)<=0x40
D+=(stub.ljust(0x40,b'\0')+blk.ljust(n,b'\0')).ljust(ADD,b'\0')
p32(0x10,APP);p32(0x1c,len(D)-0x800)
for o in range(0x800144dc-B,0x800144ec-B,4): assert w32(o)==0x200000;p32(o,0x1F8000)
open('work/new/SLPS_004.23','wb').write(D)
print('글자',len(code),'칸',len(G),'블록',hex(len(blk)),'이름표',TL)
for m in msg: print(*m)
def tw(b): return max(len(x) for x in re.sub(rb'%%',b'%',b).split(b'\n'))
if '-w' in sys.argv:
    for o,t in M.items():
        a=O[o][0];b=enc(t)
        if tw(b)>tw(a) or b.count(b'\n')!=a.count(b'\n'): print('%x %d→%d %s'%(o,tw(a),tw(b),t))
    for k,t in S.items():
        if '/' not in t and len(enc(t))>len(rows[k][0].encode('cp932')): print('%x:%x'%k,len(rows[k][0].encode('cp932')),len(enc(t)),t)
import json
json.dump({**{'%x'%o:[t,enc(t).hex()] for o,t in M.items()},**{'%x:%x'%k:[t,'2f'.join(enc(x).hex() for x in t.split('/'))] for k,t in S.items()}},open('work/enc.json','w',encoding='utf8'),ensure_ascii=False)
