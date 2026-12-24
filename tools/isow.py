"""isow.py : MODE2/2352 이미지에 데이터 쓰기 (EDC/ECC 재계산), ISO 디렉터리 레코드 수정"""
import struct,sys,os;sys.path.insert(0,os.path.dirname(__file__))
from cdecc import fix_sector_mode2form1
SEC=2352
import numpy as np
def _tables():
    e=np.zeros(256,np.uint32);f=np.zeros(256,np.uint8);b=np.zeros(256,np.uint8)
    for i in range(256):
        v=i
        for _ in range(8): v=(v>>1)^(0xD8018001 if v&1 else 0)
        e[i]=v
        j=(i<<1)^(0x11D if i&0x80 else 0)
        f[i]=j&255;b[i^(j&255)]=i
    return e,f,b
_E,_F,_B=_tables()
def _ecc(a,major,minor,mult,inc,dst):
    """a: (2352,N) 전치 배열, 12바이트부터"""
    size=major*minor
    src=a[12:]
    ea=np.zeros((major,a.shape[1]),np.uint8);eb=ea.copy()
    idx=(np.arange(major)>>1)*mult+(np.arange(major)&1)
    for _ in range(minor):
        t=src[idx]
        ea^=t;eb^=t;ea=_F[ea]
        idx=idx+inc;idx=np.where(idx>=size,idx-size,idx)
    ea=_B[_F[ea]^eb]
    a[dst:dst+major]=ea;a[dst+major:dst+2*major]=ea^eb
def fix(s):
    """s: (N,2352) uint8, MODE2 FORM1 EDC/ECC 일괄 계산"""
    a=np.ascontiguousarray(s.T).copy()
    e=np.zeros(a.shape[1],np.uint32)
    for k in range(16,2072): e=_E[(e^a[k])&255]^(e>>np.uint32(8))
    for k in range(4): a[2072+k]=(e>>np.uint32(8*k))&255
    hd=a[12:16].copy();a[12:16]=0
    _ecc(a,86,24,2,86,2076)
    _ecc(a,52,43,86,88,2248)
    a[12:16]=hd
    return a.T
def write(f,lba,data,batch=4096):
    n=(len(data)+2047)//2048
    D=np.frombuffer(data+bytes(n*2048-len(data)),np.uint8).reshape(n,2048)
    for i in range(0,n,batch):
        m=min(batch,n-i)
        f.seek((lba+i)*SEC)
        s=np.frombuffer(f.read(m*SEC),np.uint8).reshape(m,SEC).copy()
        d=D[i:i+m]
        ch=np.where((s[:,24:2072]!=d).any(1)|((s[:,18]&0x20)!=0))[0]  # 바뀐 섹터만
        if not len(ch): continue
        t=s[ch];t[:,24:2072]=d[ch];t[:,18]&=0xDF;t[:,22]&=0xDF
        s[ch]=fix(t)
        f.seek((lba+i)*SEC);f.write(s.tobytes())
def setrec(f,dirlba,pos,lba,size):
    """ISO 디렉터리 레코드(섹터 dirlba, 오프셋 pos)의 LBA/크기 변경"""
    f.seek(dirlba*SEC+24);d=bytearray(f.read(2048))
    struct.pack_into('<I',d,pos+2,lba);struct.pack_into('>I',d,pos+6,lba)
    struct.pack_into('<I',d,pos+10,size);struct.pack_into('>I',d,pos+14,size)
    write(f,dirlba,bytes(d))
