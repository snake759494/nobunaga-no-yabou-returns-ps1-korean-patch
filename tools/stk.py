"""stk.py : 코드가 스택에 한 바이트씩 만드는 문자열 찾기.
scan() → [(함수시작, sp오프셋, 문자열, [sb 명령 주소], [주소를 쓰는 명령 (주소,레지스터)])]"""
import sys,struct,re;sys.path.insert(0,'tools');import dz
from txt import dec
W=dz.W;B=dz.B
LO,HI=0x4c00//4,0x4e000//4
def funcs():
    s=[i for i in range(LO,HI) if W[i]>>16==0x27bd and W[i]&0x8000]   # addiu sp,sp,-n
    return [(a,b) for a,b in zip(s,s[1:]+[HI])]
def scan():
    out=[]
    for a,b in funcs():
        reg={0:0};st={}
        for i in range(a,b):
            w=W[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;im=w&0xffff;s=im-65536*(im>>15)
            if op==13: 
                if rs in reg: reg[rt]=reg[rs]|im
                else: reg.pop(rt,None)
            elif op==9 or op==8:
                if rs==29: reg.pop(rt,None)
                elif rs in reg: reg[rt]=reg[rs]+s&0xffffffff
                else: reg.pop(rt,None)
            elif op==15: reg[rt]=im<<16
            elif op==40 and rs==29:
                if rt in reg: st.setdefault(s,(reg[rt]&255,i))
            elif op==41 and rs==29 and rt in reg:
                st.setdefault(s,(reg[rt]&255,i));st.setdefault(s+1,(reg[rt]>>8&255,i))
            elif op in(32,33,34,35,36,37,38,10,11,12,14): reg.pop(rt,None)
            elif op==0 and (w&63)not in(8,9,24,25,26,27): 
                if (w&63)in(33,37) and rs in reg and rt in reg: reg[rd]=reg[rs]+reg[rt]
                else: reg.pop(rd,None)
            elif op==3 or (op==0 and w&63==9):
                for r in(1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,24,25): reg.pop(r,None)
            reg[0]=0
        ks=sorted(st);k=0
        while k<len(ks):
            j=k
            while j+1<len(ks) and ks[j+1]==ks[j]+1 and st[ks[j]][0]!=0: j+=1
            bs=bytes(st[x][0] for x in ks[k:j+1])
            if len(bs)>=3 and bs[-1]==0:
                t=dec(bs[:-1])
                o=ks[k]
                use=[(B+4*i,W[i]>>16&31) for i in range(a,b) if W[i]>>26==9 and W[i]>>21&31==29 and W[i]&0xffff==o and W[i]>>16&31!=29]
                out.append((B+4*a,o,t,[B+4*st[x][1] for x in ks[k:j+1]],use))
            elif len(bs)>=4: out.append((B+4*a,ks[k],'?? '+str(dec(bs))+' '+bs.hex(),[],[]))
            k=j+1
    return out
if __name__=='__main__':
    for f,o,t,sb,u in scan(): print('%x|%x|%s|%s'%(f,o,t,','.join('%x:%d'%x for x in u)))
