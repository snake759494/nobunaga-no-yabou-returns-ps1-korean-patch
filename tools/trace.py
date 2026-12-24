"""trace.py 포트 : 글자 함수(8002375c) 호출을 RAM 0x80180000에 기록. on / dump"""
import sys,struct;sys.path.insert(0,'tools')
from emu import Emu
from keystone import *
e=Emu(int(sys.argv[1]));ks=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN)
if sys.argv[2]=='on':
    src='''.set noreorder
.set noat
lui $t8,0x8018
lw $t9,0($t8)
nop
addu $t9,$t9,$t8
sh $a0,16($t9)
sh $zero,18($t9)
sw $ra,20($t9)
lw $t9,0($t8)
nop
addiu $t9,$t9,8
sw $t9,0($t8)
addiu $sp,$sp,-0x18
sw $s0,0x10($sp)
j 0x80023764
nop'''
    c=bytes(ks.asm(src,0x80190000)[0])
    e(cmd='write',addr='80180000',hex='00'*0x40);e(cmd='write',addr='80190000',hex=c.hex())
    e(cmd='write',addr='8002375c',hex=struct.pack('<2I',0x08000000|(0x190000>>2),0).hex())
else:
    n,=struct.unpack('<I',e.read(0x80180000,4));b=e.read(0x80180010,n);o=''
    print(n//8,set(hex(x) for x in struct.unpack('<%dI'%(n//4),b)[1::2]))
    for i in range(0,n,8):
        v=struct.unpack_from('<H',b,i)[0];o+=v.to_bytes(2,'big').decode('cp932','replace')
    print(o);e(cmd='write',addr='80180000',hex='00000000')
