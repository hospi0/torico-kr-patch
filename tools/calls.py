"""함수별 호출 요약: calls.py <A|B> <시작> <끝> — BSR/JSR 과 직전 인자 추정, 함수 머리(R4 저장 등)는 fn.py 로"""
import sys; K,s,e=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16); sys.argv=['x',K,'','']; sys.path.insert(0,'tools'); import fn,sh2dis
p=s; lits=set()
for a in range(s,e,2):
    w=fn.W(a)
    if w>>12==0xd: q=(a&~3)+4+(w&255)*4; lits|={q,q+2}
    if w>>12==9: lits.add(a+4+(w&255)*2)
R={}
for a in range(s,e,2):
    if a in lits: continue
    w=fn.W(a); n=w>>8&15; h=w>>12
    if w==0x4f22: print(f'--- {a:x}')
    elif w==0xb: print('    끝')
    elif h==0xd: v=fn.L((a&~3)+4+(w&255)*4); R[n]=f'{v:x}{fn.S(v)}'; 
    elif h==9: v=fn.W(a+4+(w&255)*2); R[n]=f'w{v:x}'
    elif h==0xe: R[n]='#%d'%((w&255)-(256 if w&128 else 0))
    elif h==6 and w&15==3: R[n]=R.get(w>>4&15,'?')
    elif h==5: R[n]=f'[{fn.sh2dis._ns["disasm_sh2"](fn.b[a-fn.B:a-fn.B+2],a,1)[0][2].split("@")[1].split(",R")[0]},..]'
    elif h==4 and w&255==0xb: 
        d=a+2; x=fn.W(d); print(f'  {a:x} {R.get(n,"?")}  ({", ".join(R.get(i,"-") for i in(4,5,6,7))})'); [R.pop(i,None) for i in(4,5,6,7)]
    elif h==0xb: t=a+4+((w&0xfff)-(0x1000 if w&0x800 else 0))*2; print(f'  {a:x} bsr {t:x}  ({", ".join(R.get(i,"-") for i in(4,5,6,7))})'); [R.pop(i,None) for i in(4,5,6,7)]
