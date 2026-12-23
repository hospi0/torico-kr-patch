# -*- coding: utf-8 -*-
"""음성 자막 훅. build('A'|'B', {이름:[(시작60분,끝,[줄..])]}) → 새 A.BIN 바이트
 재생 루프(A 0x06012218)의 CPK 작업 호출 리터럴 → hook, 닫기(0x060127C4) 리터럴 → fin. 상주부는 파일 끝(EXT)에 붙여 같이 적재.
 자막 = VDP1 16비트 스프라이트(명령표 END 를 우리 명령으로 이음), 스프라이트 색 오프셋만 끔(암전 독백)."""
import struct,sys,os,re
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sh2asm import assemble
B=0x6010000; EXT=0x060AF800; LIMIT=0x060F8000
V=0x25C00000; CMD=0x5000; BUF=0x6000; BUFSZ=320*32*2; Y0=199; CW,GH=14,16
FONT='C:/claude/utils/font/nanum-gothic/NanumGothicBold.ttf'
NARROW={' ':5,',':5,'.':5,'!':6,"'":5,'"':8,':':6,'~':10,'-':8,'(':7,')':7}
_c={}
def glyph(ch):
    """→ (폭, 16×14 값 0투명 1검정 2회색 3흰색)"""
    if ch in _c: return _c[ch]
    K=8; f=ImageFont.truetype(FONT,int(12.6*K)); 
    if ch==' ': r=(5,np.zeros((GH,CW),int)); _c[ch]=r; return r
    adv=NARROW.get(ch, 13 if ord(ch)>0x2000 and ch!='…' else 12 if ch=='…' else max(6,min(13,round(f.getlength(ch)/K)+1)))
    im=Image.new('L',(CW*K,GH*K),0); d=ImageDraw.Draw(im); a=f.getlength(ch); t,b=f.getbbox('뷁')[1],f.getbbox('뷁')[3]
    d.text(((adv+1)*K/2-a/2,GH*K/2-(t+b)/2),ch,font=f,fill=255)
    g=np.asarray(im.resize((CW,GH),Image.BOX)).astype(int); ink=g>=80
    P=np.pad(ink,1); o=np.zeros_like(ink)
    for y in(0,1,2):
        for x in(0,1,2): o|=P[y:y+GH,x:x+CW]
    assert not ink[0].any() and not ink[-1].any() and not ink[:,-1].any(),ch
    r=(adv,np.where(g>=165,3,np.where(ink,2,np.where(o,1,0)))); _c[ch]=r; return r
def width(t): return sum(glyph(c)[0] for c in t)+1
ASM='''
hook:
 sts.l pr,@-r15
 mov.l r4,@-r15
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 mov.l r11,@-r15
 mov.l r12,@-r15
 mov.l r13,@-r15
 mov.l r14,@-r15
 mov.l #{ST},r8
 mov.l #{START},r1
 mov.l @r1,r9
 mov.l @r8,r0
 cmp/eq r9,r0
 bt same
 bsr hide
 nop
 mov.l r9,@r8
 mov.l @(60,r15),r6
 mov.l #{TAB},r7
 mov.l #{NTAB},r3
look:
 mov r6,r1
 mov r7,r2
 mov #8,r4
cmpl:
 mov.b @r1+,r0
 mov.b @r2+,r5
 cmp/eq r0,r5
 bf nextn
 tst r0,r0
 bt found
 dt r4
 bf cmpl
 mov.b @r1,r0
 tst r0,r0
 bt found
nextn:
 add #12,r7
 dt r3
 bf look
 bra setf
 mov #0,r0
found:
 mov.l @(8,r7),r0
setf:
 mov.l r0,@(4,r8)
same:
 mov.l @(4,r8),r7
 tst r7,r7
 bt out
 mov.l #{CLOCK},r1
 mov.l @r1,r6
 sub r9,r6
 mov.l #0xFFFF,r3
page:
 mov.w @r7,r0
 extu.w r0,r0
 cmp/eq r3,r0
 bt none
 cmp/hs r0,r6
 bf none
 mov.w @(2,r7),r0
 extu.w r0,r0
 cmp/hs r0,r6
 bf hit
 bra page
 add #8,r7
none:
 bsr hide
 nop
 bra out
 nop
hit:
 mov.l @(8,r8),r0
 cmp/eq r0,r7
 bt shown
 bsr draw
 nop
 mov.l r7,@(8,r8)
shown:
 bsr chain
 nop
out:
 mov.l @r15+,r14
 mov.l @r15+,r13
 mov.l @r15+,r12
 mov.l @r15+,r11
 mov.l @r15+,r10
 mov.l @r15+,r9
 mov.l @r15+,r8
 mov.l @r15+,r4
 mov.l #{ORIG},r1
 lds.l @r15+,pr
 jmp @r1
 nop
.pool
fin:
 sts.l pr,@-r15
 mov.l r4,@-r15
 mov.l r8,@-r15
 mov.l #{ST},r8
 bsr hide
 nop
 mov #0,r0
 mov.l r0,@r8
 mov.l r0,@(4,r8)
 mov.l @r15+,r8
 mov.l @r15+,r4
 mov.l #{CLOSE},r1
 lds.l @r15+,pr
 jmp @r1
 nop
.pool
hide:
 mov #0,r0
 mov.l r0,@(8,r8)
 mov.l @(12,r8),r1
 tst r1,r1
 bt hclo
 mov.l r0,@(12,r8)
 mov.w @(2,r1),r0
 extu.w r0,r0
 mov.l #{LINK},r2
 cmp/eq r2,r0
 bf hclo
 mov.l @(24,r8),r0
 mov.w r0,@(2,r1)
 mov.l #0x8000,r0
 mov.w r0,@r1
hclo:
 mov.l @(20,r8),r0
 tst r0,r0
 bt hend
 mov #0,r0
 mov.l r0,@(20,r8)
 mov.l #{CLO},r1
 mov.w @r1,r0
 or #0x40,r0
 mov.w r0,@r1
 mov.l #0x25F80110,r1
 mov.w r0,@r1
hend:
 rts
 nop
.pool
chain:
 mov.l #0x25D0000A,r1
 mov.l #0x50EF,r0
 mov.w r0,@r1
 mov.l #{CLO},r1
 mov.w @r1,r0
 tst #0x40,r0
 bt cwalk
 and #0xBF,r0
 mov.w r0,@r1
 mov.l #0x25F80110,r1
 mov.w r0,@r1
 mov #1,r0
 mov.l r0,@(20,r8)
cwalk:
 mov.l #{V},r5
 mov r5,r1
 mov #64,r3
 mov.l #{LINK},r2
wl:
 mov.w @r1,r0
 extu.w r0,r0
 mov.l #0x8000,r4
 tst r4,r0
 bf wend
 mov.l #0x3000,r4
 and r0,r4
 mov.l #0x1000,r6
 cmp/eq r6,r4
 bt wjmp
 bra wnext
 add #32,r1
wjmp:
 mov.w @(2,r1),r0
 extu.w r0,r0
 cmp/eq r2,r0
 bt wret
 shll2 r0
 shll r0
 mov r5,r1
 add r0,r1
wnext:
 dt r3
 bf wl
wret:
 rts
 nop
wend:
 mov.w @(2,r1),r0
 mov.l r0,@(24,r8)
 mov r2,r0
 mov.w r0,@(2,r1)
 mov.l r1,@(12,r8)
 mov.l #0x5000,r0
 mov.w r0,@r1
 rts
 nop
.pool
draw:
 mov.l @(16,r8),r0
 mov #1,r1
 xor r1,r0
 mov.l r0,@(16,r8)
 mov.l #{VBUF},r10
 tst r0,r0
 bt d0
 mov.l #{BUFSZ},r1
 add r1,r10
d0:
 mov r10,r1
 mov #0,r0
 mov.l #{NCLR},r2
clr:
 mov.l r0,@r1
 mov.l r0,@(4,r1)
 dt r2
 bf/s clr
 add #8,r1
 mov.l @(4,r7),r5
 mov.l #0xFFFF,r14
line:
 mov.w @r5+,r0
 extu.w r0,r0
 cmp/eq r14,r0
 bt dend
 mov r0,r11
 shll r11
 mov.w @r5+,r0
 extu.w r0,r0
 add r0,r11
 add r10,r11
gl:
 mov.w @r5+,r0
 extu.w r0,r0
 cmp/eq r14,r0
 bt line
 mov r0,r12
 shll2 r12
 mov r12,r1
 shll2 r1
 shll2 r1
 add r1,r12
 mov.l #{FNT},r1
 add r1,r12
 mov.l @r12+,r13
 mov #16,r3
 mov r11,r6
row:
 mov.l @r12+,r2
 mov r6,r1
px:
 tst r2,r2
 bt rowe
 mov r2,r0
 shlr16 r0
 shlr8 r0
 and #0xC0,r0
 tst r0,r0
 bt skip
 cmp/eq #0x40,r0
 bf ink
 mov.w @r1,r0
 tst r0,r0
 bf skip
 mov.l #0x8000,r0
 bra put
 nop
ink:
 tst #0x40,r0
 bt gray
 mov.l #0xFFFF,r0
 bra put
 nop
gray:
 mov.l #0xC210,r0
put:
 mov.w r0,@r1
skip:
 shll2 r2
 bra px
 add #2,r1
rowe:
 mov.l #640,r0
 dt r3
 bf/s row
 add r0,r6
 bra gl
 add r13,r11
dend:
 mov.l #{VCMD},r1
 mov.l #0x000A,r0
 mov.w r0,@r1
 mov #0,r0
 mov.w r0,@(12,r1)
 mov.w r0,@(14,r1)
 add #32,r1
 mov.w r0,@r1
 mov.w r0,@(6,r1)
 mov.w r0,@(12,r1)
 mov.l #0x00A8,r0
 mov.w r0,@(4,r1)
 mov r10,r0
 mov.l #{V},r2
 sub r2,r0
 shlr2 r0
 shlr r0
 mov.w r0,@(8,r1)
 mov.l #0x2820,r0
 mov.w r0,@(10,r1)
 mov.l #{Y0},r0
 mov.w r0,@(14,r1)
 add #32,r1
 mov.l #0x8000,r0
 mov.w r0,@r1
 rts
 nop
'''
def labels(src,base):
    # 라벨 주소: 조립기 1패스와 같은 방식으로 표식을 심어 얻음
    out={}
    for n in('hook','fin'):
        m=assemble(src+'\n .long %s\n'%n,base); out[n]=struct.unpack('>I',m[-0:] [-4:])[0] if 0 else None
    return out
def lit_at(b,pc):
    w=struct.unpack_from('>H',b,pc-B)[0]; assert w>>12==0xd,hex(pc); q=(pc&~3)+4+(w&255)*4; return q,struct.unpack_from('>I',b,q-B)[0]
def addrs(K,b):
    d=0 if K=='A' else 0x10
    L=lambda pc: lit_at(b,pc+d)
    assert b[0x6012218+d-B:0x601221e+d-B]==bytes.fromhex('4f227ff0e300')
    clo=struct.unpack_from('>I',b,0x60136a8+d-B)[0]; assert struct.unpack_from('>I',b,0x60136a0+d-B)[0]-clo==0x12
    r=dict(CLOCK=L(0x6012224)[1],START=L(0x6012228)[1],hookq=L(0x6012236)[0],ORIG=L(0x6012236)[1],finq=L(0x60127c4)[0],CLOSE=L(0x60127c4)[1],CLO=clo)
    return r
def build(K,subs,quiet=False):
    b=open(os.path.join(os.path.dirname(__file__),'..','work',K+'.BIN'),'rb').read(); a=addrs(K,b)
    chars=sorted({c for P in subs.values() for _,_,ls in P for l in ls for c in l}); ix={c:i for i,c in enumerate(chars)}
    base=EXT; ST=EXT; code=EXT+0x20
    tab=code+0x400; names=sorted(subs); fnt=tab+12*len(names)
    F=b''
    for c in chars:
        w,g=glyph(c); F+=struct.pack('>I',w*2)
        for y in range(GH): v=0; [v:=v|int(g[y,x])<<(30-2*x) for x in range(CW)]; F+=struct.pack('>I',v)
    pg=fnt+len(F); P=b''; T=bytearray(); npg=sum(len(x)+1 for x in subs.values()); txt=pg+8*npg; tabb=b''
    for n in names:
        assert len(n)<=8,n; tabb+=n.encode().ljust(8,b'\0')+struct.pack('>I',pg+len(P)); last=0
        for t0,t1,ls in subs[n]:
            assert last<=t0<t1<0xFFFF and 1<=len(ls)<=2,(n,t0,t1); last=t1
            P+=struct.pack('>HHI',t0,t1,txt+len(T))
            for i,l in enumerate(ls):
                w=width(l); assert w<=308,(n,l,w); x=(320-w)//2; row=(i+2-len(ls))*16
                T+=struct.pack('>HH',x,row*640//1 if row==0 else 16*640)+b''.join(struct.pack('>H',ix[c]) for c in l)+b'\xff\xff'
            T+=b'\xff\xff'
        P+=b'\xff\xff'*4
    k=dict(ST=ST,TAB=tab,NTAB=len(names),V=V,LINK=CMD//8,VBUF=V+BUF,BUFSZ=BUFSZ,NCLR=BUFSZ//8,FNT=fnt,VCMD=V+CMD,Y0=Y0,**{x:a[x] for x in('START','CLOCK','ORIG','CLOSE','CLO')})
    src=re.sub(r'\{(\w+)\}',lambda m:'0x%X'%k[m[1]],ASM)
    c=assemble(src,code); assert len(c)<=0x400,len(c)
    # fin 주소 = 라벨을 리터럴로 뽑음
    fin=struct.unpack('>I',assemble(src.replace('hook:\n','hook:\n',1)+'\n mov.l #fin,r0\n',code)[-4:])[0]
    ext=bytes(0x20)+c.ljust(0x400,b'\0')+tabb+F+P+bytes(T); assert EXT+len(ext)<=LIMIT,hex(EXT+len(ext))
    o=bytearray(b.ljust(EXT-B,b'\0')); struct.pack_into('>I',o,a['hookq']-B,code); struct.pack_into('>I',o,a['finq']-B,fin); o+=ext
    if not quiet: print(K,'글자',len(chars),'파일',len(names),'쪽',npg-len(names),'덧붙임',len(ext),'끝',hex(EXT+len(ext)),{x:hex(v) for x,v in a.items()},'fin',hex(fin))
    return bytes(o),dict(fin=fin,hook=code,ST=ST,**a)
