"""callers.py 오프셋… : 문구를 쓰는 함수와 그 함수를 부르는 곳(안 쓰이는 문구 찾기)"""
import sys,json;sys.path.insert(0,'tools');A=sys.argv[1:];sys.argv=['x']
import dz,txt
W=dz.W;B=dz.B;O,R=txt.rows()
J={}
for i,w in enumerate(W):
    if w>>26 in(2,3): J.setdefault((w&0x3ffffff)<<2|0x80000000,[]).append(B+4*i)
def fn(a):
    i=(a-B)//4
    while not(W[i]>>16==0x27bd and W[i]&0x8000): i-=1
    # 앞쪽 jr ra 뒤까지
    k=i
    while k>i-6 and W[k-2]!=0x03e00008: k-=1
    return B+4*(k if W[k-2]==0x03e00008 else i)
for s in A:
    if s.startswith('8'): r=[int(s,16)];
    else: r=[(x[1] if x[1]>=0x80000000 else x[1]+B) for x in R.get(int(s,16),[]) if x[0]=='i']
    print(s,[('fn %x'%fn(a) if not s.startswith('8') else 'fn '+s,[hex(c) for c in J.get(fn(a) if not s.startswith('8') else a,[])]) for a in r] or R.get(int(s,16)))
