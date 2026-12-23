"""재생 함수별로 넘기는 이름 모으기: names.py <A|B>"""
import sys; K=sys.argv[1]; sys.argv=['x',K,'','']; sys.path.insert(0,'tools'); import fn,collections,re
off=0 if K=='A' else 0x10
F={'이동6011b74':0x6011b74,'영상6011bc4':0x6011bc4,'c48':0x6011c48,'소리6011dce':0x6011dce,'e56':0x6011e56,'비동기6012f54':0x6012f54}
import struct
for r in (0x6011b74,0x6011bc4,0x6011dce,0x6011e56,0x6012f54): pass
lit=set(); R={}; O=collections.defaultdict(list)
for a in range(fn.B,0x6036000,2):
    if a in lit: continue
    w=fn.W(a)
    if w>>12==0xd: q=(a&~3)+4+(w&255)*4; lit|={q,q+2}; R[w>>8&15]=fn.L(q)
    elif w>>12==9: lit.add(a+4+(w&255)*2); R.pop(w>>8&15,None)
    t=None
    if w&0xf0ff==0x400b: t=R.get(w>>8&15)
    elif w>>12==0xb: t=a+4+((w&0xfff)-(0x1000 if w&0x800 else 0))*2
    if t:
        w2=fn.W(a+2); v=R.get(4); 
        s=fn.S(v) if v else ''
        O[t].append((a,s.strip()))
if __name__=='__main__':
    for t,L in sorted(O.items(),key=lambda x:-len(x[1])):
        N=[s for a,s in L if re.match(r'"[A-Z0-9_]{3,12}"$',s)]
        if len(N)>2: print(hex(t),len(L),len(N),N[:400])
