"""s.py 포트 명령... : run:N  버튼[:대기]  shot:이름  hold:버튼:N  save:/load:  — 캡처는 work/s/"""
import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from emu import Emu
e=Emu(int(sys.argv[1]));os.makedirs('work/s',exist_ok=True)
for a in sys.argv[2:]:
    p=a.split(':')
    if p[0]=='run': e.run(int(p[1]))
    elif p[0]=='shot': e.shot('work/s/%s.png'%p[1])
    elif p[0]=='hold': e(cmd='tap',btn=p[1],frames=int(p[2]),run=int(p[2])+3)
    elif p[0] in('save','load'): e(cmd=p[0],path=os.path.abspath('work/s/%s.st'%p[1]))
    elif p[0]=='ram': open('work/s/%s.ram'%p[1],'wb').write(e.read(0x80000000,0x200000))
    elif p[0]=='w': e(cmd='write',addr=p[1],hex=p[2])
    else: e.tap(p[0],4,int(p[1]) if len(p)>1 else 20)
