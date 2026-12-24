"""raw.py 파일 bpp 폭(픽셀) 오프셋 높이 팔레트오프셋 출력 : 날 그림 보기 (팔레트 -1이면 회색)"""
import sys,numpy as np
from PIL import Image
def col(a): a=a.astype(int);return np.stack([(a&31)<<3,(a>>5&31)<<3,(a>>10&31)<<3],-1).astype('u1')
def view(d,bpp,w,o,h,p):
    n=w*bpp//8;h=min(h,(len(d)-o)//n);a=np.frombuffer(d[o:o+n*h],'u1').reshape(h,n)
    if bpp==4: a=np.stack([a&15,a>>4],-1).reshape(h,w)
    if bpp==16: return col(np.frombuffer(d[o:o+n*h],'<u2').reshape(h,w))
    if p<0: return np.repeat((a*(17 if bpp==4 else 1))[...,None],3,2).astype('u1')
    P=np.frombuffer(d[p:p+(32 if bpp==4 else 512)],'<u2')
    P=np.concatenate([P,np.zeros(256,'<u2')])
    return col(P)[a]
if __name__=='__main__':
    f,b,w,o,h,p,out=sys.argv[1:8];Image.fromarray(view(open(f,'rb').read(),int(b),int(w),int(o,0),int(h),int(p,0))).save(out)
