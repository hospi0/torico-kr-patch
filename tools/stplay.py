"""스테이트에서 재생 중 이름·경과 시간·복귀 주소·색 오프셋: stplay.py 이름..."""
import struct,re,sys
for n in sys.argv[1:]:
    D=f'work/mem/{n}/'; h=open(D+'WorkRAMH.bin','rb').read(); r=struct.unpack('>256H',open(D+'VDP2_REGS.bin','rb').read())
    L=lambda a: struct.unpack_from('>I',h,a-0x6000000)[0]
    print('==',n,'종류',L(0x60894a0),'경과 %.2f초'%(L(0x6089430)/60),'프레임',L(0x6089434),'색오프셋',['%x'%x for x in r[0x88:0x90]],'우선순위',['%x'%x for x in r[0x78:0x7e]])
    for a in range(0x60ffc00,0x6100000,4):
        v=L(a)
        if 0x6010000<=v<0x60af000:
            m=re.match(rb'[A-Z0-9_]{4,14}\0',h[v-0x6000000:v-0x6000000+16]); w=struct.unpack_from('>H',h,v-4-0x6000000)[0]
            if m: print('  이름 %x'%a,m[0][:-1].decode())
            elif not v&1 and v<0x6036000 and (w>>12==0xb or w&0xf0ff==0x400b): print('  복귀 %x:%x'%(a,v),end='')
    print()
