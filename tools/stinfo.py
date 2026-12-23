"""스테이트 덤프 요약: 재생 변수·VDP2 레지스터·빈 RAM 구간·VDP1 명령표"""
import struct,sys
A=open('work/A.BIN','rb').read()
for n in sys.argv[1:]:
    D=f'work/mem/{n}/'; h=open(D+'WorkRAMH.bin','rb').read(); l=open(D+'WorkRAML.bin','rb').read()
    L=lambda a: struct.unpack_from('>I',h,a-0x6000000)[0]
    print('==',n,'프로그램 다른 바이트',sum(x!=y for x,y in zip(A,h[0x10000:0x10000+len(A)])),'/',len(A))
    print(' 시계',hex(L(0x6036CBC)),'핸들',hex(L(0x6089420)),'갈래',h[0x36CA5], h[0x36CA0:0x36CB0].hex())
    r=struct.unpack('>256H',open(D+'VDP2_REGS.bin','rb').read())
    print(' REG',' '.join(f'{i*2:x}:{v:x}' for i,v in enumerate(r[:0x90]) if v))
    for nm,b,base in(('H',h,0x6000000),('L',l,0x200000),('V2',open(D+'VDP2_VRAM.bin','rb').read(),0x25e00000),('V1',open(D+'VDP1_VRAM.bin','rb').read(),0x25c00000)):
        s=0; o=[]
        for i in range(0,len(b)+1024,1024):
            if i>=len(b) or b[i:i+1024].strip(b'\0'):
                if i-s>=8192: o.append(f'{base+s:x}~{base+i:x}')
                s=i+1024
        print(' 0구간',nm,o)
    v=open(D+'VDP1_VRAM.bin','rb').read(); p=0
    for k in range(40):
        c=struct.unpack_from('>16H',v,p); print('  cmd',hex(p),' '.join('%04x'%x for x in c[:14]))
        if c[0]&0x8000: break
        j=c[0]>>12&7; p=c[1]*8 if j in(1,5) else p+32
        if p>len(v)-32: break
