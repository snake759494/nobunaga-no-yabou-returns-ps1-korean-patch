"""dz.py d 주소 개수 | r 주소[ 끝] : 역어셈블(문자열 주석) / 참조 찾기 | j 주소 : 호출처"""
import struct,sys
from capstone import *
EX='work/ex/SLPS_004.23';B=0x8000f800
d=open(EX,'rb').read();W=struct.unpack('<%dI'%(len(d)//4),d[:len(d)//4*4]);md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32)
GP=None
def st(v):
    o=v-B
    if 0x800<=o<len(d):
        e=d.find(b'\0',o);b=d[o:e]
        if 2<=len(b)<60:
            try:
                t=b.decode('cp932')
                if all(c>=' ' or c=='\n' for c in t): return ' "%s"'%t.replace('\n','\\n')
            except: pass
    return ''
def scan(lo=0x800,hi=None):
    """(코드주소, 종류, 만든 주소, lui위치)"""
    hi16={};out=[]
    for i in range(lo//4,(hi or len(d))//4):
        w=W[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;im=w&0xffff;s=im-65536*(im>>15)
        if op==15: hi16[rt]=(im<<16,i);continue
        if op in(9,8,32,33,35,36,37,40,41,43,34,38,42,46):
            if rs in hi16 and i-hi16[rs][1]<40: out.append((B+4*i,op,(hi16[rs][0]+s)&0xffffffff,B+4*hi16[rs][1]))
            elif rs==28: out.append((B+4*i,op,(GPV+s)&0xffffffff,0))
            if op in(9,8,32,33,35,36,37) and rt in hi16 and rt!=28: hi16.pop(rt)
        elif op==0 and (w&63) in(33,37,0,2,3,35) : hi16.pop(w>>11&31,None)
        elif op in(10,11,12,13): hi16.pop(rt,None)
    return out
def gp():
    for i in range(0x200,len(W)):
        if W[i]>>16==0x3c1c:
            for k in range(1,4):
                if W[i+k]>>16==0x279c: s=W[i+k]&0xffff;return ((W[i]&0xffff)<<16)+s-65536*(s>>15)
GPV=gp()
def dis(a,n):
    an={x[0]:x[2] for x in scan(max(0x800,a-B-200),a-B+4*n)}
    for k in range(n):
        p=a+4*k;w=W[(p-B)//4];x=next(md.disasm(struct.pack('<I',w),p),None);v=an.get(p)
        print('%08x  %-7s %s%s'%(p,x.mnemonic if x else '.word',x.op_str if x else '%08x'%w,'   ; %08x%s'%(v,st(v)) if v else ''))
if __name__=='__main__':
    c=sys.argv[1];a=int(sys.argv[2],16)
    if c=='d': dis(a,int(sys.argv[3]))
    elif c=='r':
        e=int(sys.argv[3],16) if len(sys.argv)>3 else a+1
        for q in scan():
            if a<=q[2]<e: print('%08x op%d -> %08x'%q[:3],st(q[2]))
        for o in range(0x800,len(d)-3,4):
            if a<=W[o//4]<e: print('word at %08x'%(o+B),hex(W[o//4]))
    elif c=='j':
        t=(a&0xfffffff)>>2
        print(*[hex(B+4*i) for i,w in enumerate(W) if w in(0x0c000000|t,0x08000000|t)])
