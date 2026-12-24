import sys;sys.path.insert(0,'tools')
import iso
def src(): return 'Nobunaga no Yabou - Returns (Japan) (Track 1).bin'
class Disc(iso.Disc):
    def walk(s): return [x[:3] for x in super().walk()]
