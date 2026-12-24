"""full.py 포트 상태 이름 초 [me=16] [mode=win|lose] : 화면을 보고 스스로 판단하며 새 게임부터 결말까지 이어서 진행.
새 문구가 나오면 work/seen에, 전체 흐름은 work/full/<이름>_NNN.png에. 한글 구간 밖의 가나·한자 글자가 찍히면 '일본어' 로 기록"""
import sys,os,json,time,struct;sys.path.insert(0,'tools');A=sys.argv[1:]
OPT=dict(a.split('=') for a in A if '=' in a);port,st,nm,sec=int(A[0]),A[1],A[2],float(A[3])
sys.argv=['x','0','cmd','port=%d'%port];src=open('tools/monkey.py',encoding='utf8').read().split('import numpy')[0]
src=src.replace("work/seen.json'","work/_none.json'");_o=OPT;exec(src);OPT=_o;import random
import numpy as np
E1=Emu(port);e=E1;F=os.path.abspath('work/s/_f%d.png'%port);os.makedirs('work/full',exist_ok=True);log=open('work/full/%s.txt'%nm,'a',encoding='utf8')
def P_(*a): print('%4d'%(time.time()-t0),*a,file=log,flush=True)
if st!='-': e(cmd='load',path=os.path.abspath('work/s/%s.st'%st));e.run(3)
e(cmd='write',addr='80180000',hex='00'*16);e(cmd='write',addr='80190000',hex=HK);e(cmd='write',addr='8002375c',hex=struct.pack('<2I',0x08000000|(0x190000>>2),0).hex())
pos=0;buf=b'';SE={};ME=set(int(x) for x in OPT.get('me','16').split(','));mode=OPT.get('mode','win');n=0;JP=set();HUM=ME|set(int(x) for x in OPT.get('hum','16').split(','))
def text():
    global pos,buf
    k,=struct.unpack('<I',e.read(0x80180000,4));new=b''
    if k!=pos:
        d=e.read(0x80180010,0x8000)
        for i in range(max(pos,k-0x7ff8),k,8): new+=d[i&0x7ff8:(i&0x7ff8)+2][::-1]
        pos=k;buf=(buf+new)[-1200:]
        for i in range(0,len(new),2):
            c=new[i]<<8|new[i+1]
            if (0x829f<=c<=0x8396 or 0x8c00<=c<0xa000 or c>=0xe000) and c not in JP: JP.add(c);P_('일본어 %04x'%c);shot('jp_%04x'%c)
        for key,ch in PAT.items():
            if key in SE: continue
            q=max(0,len(buf)-len(new)-sum(map(len,ch))*2);ok=1
            for c in ch:
                q=buf.find(c,q)
                if q<0: ok=0;break
                q+=len(c)
            if ok: SE[key]=1;P_('문구',key,ENC[key][0][:40]);PEND.append(key)
PEND=[]
def shot(k): e.shot(F);Image.open(F).convert('RGB').save('work/full/%s_%s.png'%(nm,k.replace(':','_')))
def img(): e.shot(F);return np.asarray(Image.open(F).convert('RGB').resize((352,240),Image.NEAREST),int)
def tap(b,w):
    e.tap(b,4,w);text()
    if PEND: e.run(8);shot('t_'+PEND[0]);PEND.clear()
TX=[148,180,212,244,276,307] # 전략 메뉴 여섯 칸
def info():
    v=img();q=np.median(v[33:45,253],0);r=np.median(v[189:192,30:80].reshape(-1,3),0);war=q[0]>90 and q[1]<70 and q[2]<70 and r[2]>90 and r[0]<70
    hi=[i for i,x in enumerate(TX) if np.percentile(v[18:27,x-12:x+13,0],70)>205]
    sub=0
    return v,war,hi
R2=lambda a:struct.unpack('<h',e.read(a,2))[0]
def own(): return struct.unpack('<17h',e.read(0x8005da70,34))
def W2(a,x): e(cmd='write',addr='%x'%a,hex=struct.pack('<h',x).hex())
TRY={}
def season(): return e.read(0x800781ec,2).hex()+e.read(0x80078654,2).hex()
last=None;turn=0;same=0;lastv=None
if __name__=='__main__':
  while time.time()-t0<sec:
    v,war,hi=info();o=own();cnt=sum(x in ME for x in o)
    if (o,war)!=last:
        P_('땅',cnt,'소유',o,'전투' if war else '');n+=1;Image.fromarray(v.astype(np.uint8)).save('work/full/%s_%03d.png'%(nm,n));last=(o,war)
    same=same+1 if lastv is not None and np.abs(lastv-v).mean()<.3 else 0;lastv=v
    if same==40: P_('화면 정지');shot('stop');
    if same>60: break
    if cnt==17 and not war:   # 통일: 건드리지 않고 결말을 촘촘히 촬영
        e(cmd='save',path=os.path.abspath('work/s/win_%s.st'%nm));L=[];pv=None;st_=0
        for k in range(400):
            e.run(25);text();PEND.clear();v=info()[0]
            if pv is None or np.abs(v-pv).mean()>2: L.append(v.astype(np.uint8));st_=0
            else: st_+=1
            pv=v
            if st_ in (8,16): e.tap('a',4,5)
            if st_>40: break
        M=Image.new('RGB',(352*8,240*(-(-len(L)//8))))
        for k,x in enumerate(L): M.paste(Image.fromarray(x),(k%8*352,k//8*240))
        M.save('work/im/end_%s.png'%nm);P_('결말 장면',len(L));break
    if war:
        cc=R2(0x800781cc);att=o[cc] in ME if 0<=cc<17 else 1
        if mode=='win':
            for k in range(1,5): W2(0x8005d9a6+4*k+(0 if att else 2),0)
            if att: [W2(0x8005dab4+2*i,9999) for i in range(17) if o[i] not in ME]   # 군량이 하루 만에 바닥남
            else: W2(0x800781d0,9999)
        elif mode=='lose':
            for k in range(5): W2(0x8005d9a6+4*k+(2 if att else 0),0)
        bt=[i for i,x in enumerate((212,244,276,308)) if np.percentile(v[18:27,x-12:x+13,0],70)>205]
        if bt and cc>=0 and random.random()<(.2 if mode=='free' else .7):
            for _ in range(3-bt[0]): tap('right',15)
            tap('a',30);continue
        if mode=='free' and random.random()<.5: tap(random.choice(['up','down','left','right']),18)
        if same>=3:
            tap(random.choice(['b','b','up','down','left','right']),20)
        tap('a',30);continue
    if hi:
        cc=R2(0x800781cc)
        if 0<=cc<17 and o[cc] in HUM:
            my=o[cc] in ME
            turn+=1
            if mode=='win' and my:
                for off,x in ((0x44,300),(0x66,150),(0x88,150),(0xaa,150),(0xcc,80),(0xee,90),(0x198,900),(0x1ba,900)): W2(0x8005da70+off+2*cc,x)
                for i in range(17):
                    if o[i] not in ME: W2(0x8005da70+0x44+2*i,5)
            elif mode=='lose': W2(0x8005da70+0x44+2*cc,0)
            e.run(3)
            def goto(t):
                for _ in range(14):
                    h=info()[2]
                    if not h: e.run(12);continue
                    if h[0]==t: return 1
                    tap('right' if h[0]<t else 'left',22)
            def got(k):
                q=0
                for ch in PAT[k]:
                    q=buf.find(ch,q)
                    if q<0: return 0
                return 1
            if mode=='free':
                if OPT.get('keep') and my:
                    for off,x in ((0x44,120),(0x198,200),(0x1ba,200)): W2(0x8005da70+off+2*cc,x)
                for _ in range(2): tap('b',25)
                t=random.choice([0,0,1,1,1,2,2,3,4,5]) if turn%6 else 5
                if goto(t):
                    tap('a',40)
                    if t==5: tap('a',50)
                    elif t==4: tap('a',40)      # 기능: 메시지 속도만
                    else:
                        for _ in range(random.randrange(6)): tap('down',15)
                        tap('a',50)
                        for _ in range(random.randrange(4,9)):
                            if random.random()<.3: tap(random.choice(['down','right','up']),15)
                            if random.random()<.45: tap('up',15)
                            tap('a',45)
                continue
            if mode=='win' and my and TRY.get((cc,season()),0)<2:
                TRY[cc,season()]=TRY.get((cc,season()),0)+1
                for _ in range(2): tap('b',25)
                if goto(0):
                    tap('a',45);tap('down',22);buf=b'';tap('a',70)
                    if got('1c0c') or got('1b80'):
                        for _ in range(random.randrange(3)): tap('down',18)
                        tap('a',60)
                        for _ in range(2): tap('left',15);tap('left',15);tap('up',15);tap('a',60)
                        for _ in range(3): tap('a',60)
                    else: P_('공격 불가',cc)
            else:
                for _ in range(3): tap('b',30)
                if goto(5): tap('a',50);tap('a',50)
            continue
    if same>=5: [tap('b',30) for _ in range(3)]
    tap('a',40)
  P_('끝',turn,'회');shot('end');e(cmd='save',path=os.path.abspath('work/s/full_%s.st'%nm))
  json.dump(SE,open('work/full/%s.json'%nm,'w'))
