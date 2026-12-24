"""kofont.py : 한글 16x15 1bpp 글리프 생성 (Krom 형식: 행당 2바이트 빅엔디언, MSB=왼쪽)"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
FONT='tools/Galmuri14.ttf'; SIZE=15   # 갈무리14 원래 크기(1500/em = 15px), 확대·축소 없음
def ks2350():
    out=[]
    for hi in range(0xb0,0xc9):
        for lo in range(0xa1,0xff):
            out.append(bytes([hi,lo]).decode('euc-kr'))
    return out
_f={}
def glyph(ch,font=FONT,size=SIZE,dx=0,dy=0):
    k=(font,size)
    if k not in _f: _f[k]=ImageFont.truetype(font,size)
    im=Image.new('L',(32,32),0);d=ImageDraw.Draw(im);d.fontmode='1'
    d.text((dx,dy),ch,font=_f[k],fill=255)
    a=np.array(im)>0;assert not a[15:].any() and not a[:,16:].any(),'칸 넘침 '+ch
    return a[:15,:16]
def pack(a):
    out=bytearray()
    for r in range(15):
        w=0
        for c in range(16):
            if a[r,c]: w|=1<<(15-c)
        out+=w.to_bytes(2,'big')
    return bytes(out)
def sheet(chars,path,**kw):
    n=len(chars);cols=32;rows=(n+cols-1)//cols
    im=np.zeros((rows*16,cols*17),np.uint8)
    for i,ch in enumerate(chars):
        a=glyph(ch,**kw);r,c=divmod(i,cols);im[r*16:r*16+15,c*17:c*17+16]=a*255
    Image.fromarray(im).resize((cols*17*3,rows*16*3),Image.NEAREST).save(path)
