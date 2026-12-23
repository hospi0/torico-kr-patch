"""구간 역어셈블(RTS 에서 안 멈춤, 리터럴 건너뜀, 지연 슬롯 포함): rng.py <A|B> <시작> <끝>"""
import sys; K,s,e=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16); sys.argv=['x',K,'','']; sys.path.insert(0,'tools'); import fn,sh2dis
lit=set()
for a in range(s-0x400,e,2):
    w=fn.W(a)
    if a in lit: continue
    if w>>12==0xd: q=(a&~3)+4+(w&255)*4; lit|={q,q+2}
    if w>>12==9: lit.add(a+4+(w&255)*2)
for a in range(s,e,2):
    if a in lit: continue
    w=fn.W(a); t=sh2dis.dis(fn.b,fn.B,a,1)[0][16:]
    if w>>12==0xd: v=fn.L((a&~3)+4+(w&255)*4); t=f'R{w>>8&15} = {v:08x}{fn.S(v)}'
    elif w>>12==9: t=f'R{w>>8&15} = w{fn.W(a+4+(w&255)*2):04x}'
    print(f'{a:08x} {t}')
