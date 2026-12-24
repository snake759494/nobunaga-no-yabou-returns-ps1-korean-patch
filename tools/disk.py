"""disk.py : 원본 Track 1 복사 → 실행 파일(커짐)·그림·동영상 기록. 실행 파일 뒤의 작은 파일들은 트랙 끝 빈 섹터로 옮김"""
import sys,os,shutil,struct,glob,pickle;sys.path.insert(0,'tools')
import isow,numpy as np
from iso import Disc
N='Nobunaga no Yabou - Returns (%s)';S=N%'Japan'+' (Track 1).bin';K=N%'Korean'+' (Track 1).bin';SEC=2352
if __name__=='__main__':
    d=Disc(S);W={n:(l,z,dl,dp) for n,l,z,dl,dp in d.walk()}
    shutil.copyfile(S,K)
    for t in range(2,9):
        k=K.replace('Track 1','Track %d'%t)
        if not os.path.exists(k): shutil.copyfile(S.replace('Track 1','Track %d'%t),k)
    open(N%'Korean'+'.cue','w',newline='\r\n').write(open(N%'Japan'+'.cue').read().replace('Japan','Korean'))
    exe=open('work/new/SLPS_004.23','rb').read();assert len(exe)==228*2048
    with open(K,'r+b') as f:
        free=24336
        def raw(l): f.seek(l*SEC);return f.read(SEC)
        def new(data,eof=True):
            """빈 섹터에 새 자료 기록(서브헤더는 데이터 파일 형식)"""
            global free
            l=free;n=(len(data)+2047)//2048
            for i in range(n):
                h=raw(l+i);sm=0x89 if i==n-1 else 0x08
                f.seek((l+i)*SEC+16);f.write(bytes([0,0,sm,0]*2)+b'\xff'*2048)   # 이어서 write가 실제 값과 EDC 기록
            isow.write(f,l,data);free+=n;return l
        # SYSTEM.CNF
        l,z,dl,dp=W['/SYSTEM.CNF'];isow.setrec(f,dl,dp,new(d.readfile(l,z)),z)
        # ALLTIM 디렉터리(234)와 그 안의 IVS_1, IVS_2
        nl=new(d.read(234));v=bytearray(d.read(234))
        assert struct.unpack_from('<I',v,2)[0]==234
        struct.pack_into('<I',v,2,nl);struct.pack_into('>I',v,6,nl);isow.write(f,nl,bytes(v))
        r=d.read(22);p=0;ok=0                       # 루트 디렉터리에서 ALLTIM 찾기
        rl=struct.unpack_from('<I',d.read(16),158)[0];r=d.read(rl)
        while r[p]:
            if r[p+33:p+33+r[p+32]]==b'ALLTIM': isow.setrec(f,rl,p,nl,2048);ok=1
            p+=r[p]
        assert ok
        pv=d.read(16);pz=struct.unpack_from('<I',pv,132)[0]
        for o,e in ((140,'<'),(144,'<'),(148,'>'),(152,'>')):   # 경로표 4벌
            l=struct.unpack_from(e+'I',pv,o)[0]
            if not l: continue
            t=bytearray(d.read(l));q=0;ok=0
            while q<pz:
                n=t[q]
                if t[q+8:q+8+n]==b'ALLTIM': assert struct.unpack_from(e+'I',t,q+2)[0]==234;struct.pack_into(e+'I',t,q+2,nl);ok=1
                q+=8+n+(n&1)
            assert ok;isow.write(f,l,bytes(t))
        for n in ('IVS_1','IVS_2'):
            l,z,dl,dp=W['/ALLTIM/%s.TIM'%n];isow.setrec(f,nl,dp,new(d.readfile(l,z)),z)
        assert free==24336+18
        # 실행 파일
        l,z,dl,dp=W['/SLPS_004.23']
        for i in range(228): f.seek((l+i)*SEC+16);f.write(bytes([0,0,0x89 if i==227 else 8,0]*2)+b'\xff'*2048)
        isow.write(f,l,exe);isow.setrec(f,dl,dp,l,len(exe))
        # 그림
        for r0,_,fs in os.walk('work/new'):
            for n in fs:
                k='/'+os.path.relpath(os.path.join(r0,n),'work/new').replace('\\','/')
                if k=='/SLPS_004.23': continue
                b=open(os.path.join(r0,n),'rb').read();l,z,_,_=W[k];assert len(b)==z,k
                isow.write(f,l,b)
        # 동영상 : pkl = [(섹터 상대번호, 2352바이트)]
        for p in glob.glob('work/mov/*.pkl'):
            l=W['/MOVIE/%s.STR'%os.path.basename(p)[:-4]][0]
            L=pickle.load(open(p,'rb'));A=np.stack([np.frombuffer(b,np.uint8) for _,b in L]).copy();A=isow.fix(A)
            for (s,_),x in zip(L,A): f.seek((l+s)*SEC);f.write(x.tobytes())
            print(p,len(L))
    print('완료',K)
