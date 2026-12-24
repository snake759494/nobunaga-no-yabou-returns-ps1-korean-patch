"""txt.py : 실행 파일 문자열 목록과 참조. rows() → {오프셋:(바이트,표기)}, refs → {오프셋:[('i',코드,lui,op)|('w',오프셋)]}"""
import sys,re,struct;sys.path.insert(0,'tools');import dz
d=dz.d;B=dz.B
def dec(b):
    o='';i=0
    while i<len(b):
        c=b[i]
        if 0x81<=c<=0x9f or 0xe0<=c<=0xfc:
            try:o+=b[i:i+2].decode('cp932')
            except: return None
            i+=2
        elif c==10:o+='|';i+=1
        elif c<0x20 or c in(0x7f,0x80,0xa0) or c>0xfc:o+='{%02x}'%c;i+=1
        elif c<0x7f:o+=chr(c);i+=1
        else:o+=bytes([c]).decode('cp932');i+=1
    return o
def refs():
    R={}
    for a,op,v,l in dz.scan(): R.setdefault(v-B,[]).append(('i',a-B,l-B if l else 0,op))
    for i in range(0x200,len(dz.W)):
        v=dz.W[i]-B
        if 0x800<=v<len(d): R.setdefault(v,[]).append(('w',4*i))
    return R
SEG=[(0x800,0x3c00),(0x68400,0x68c80)]
def rows():
    R=refs();out={}
    for lo,hi in SEG:
        o=lo
        while o<hi:
            if d[o]==0: o+=1;continue
            e=d.find(b'\0',o);c=dec(d[o:e])
            if c is None or '{' in c:            # 분기표 뒤에 붙은 문자열
                q=[x for x in range((o+4)&~3,e,4) if (x in R) and ('{' not in (dec(d[x:e]) or '{'))]
                if not q: o=e;continue
                o=q[0];c=dec(d[o:e])
            out[o]=(d[o:e],c);o=e
    return out,R
if __name__=='__main__':
    O,R=rows()
    for o in sorted(O):
        b,t=O[o];r=R.get(o,[])
        print('%x|%d|%s|%s'%(o,len(b),''.join('w' if x[0]=='w' else 'i' if x[2] else 'g' for x in r) or '-',t))
