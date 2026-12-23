"""함수 단위 요약: fn.py <A|B> <주소> — 리터럴 값 붙인 역어셈블 / fn.py A callers <주소> / fn.py A list <시작> <끝> = 함수별 호출 목록"""
import sys,struct,re
sys.path.insert(0,'tools'); import sh2dis
b=open(f'work/{sys.argv[1]}.BIN','rb').read(); B=0x6010000
W=lambda a: struct.unpack_from('>H',b,a-B)[0]; L=lambda a: struct.unpack_from('>I',b,a-B)[0]
def starts(): return [a for a in range(B,0x609d000+0x9000,2) if W(a)==0x4f22 or (W(a)&0xff80)==0x7f80 and W(a-2) in(9,0xffff) ]
def S(v):
    o=v-B
    if 0<=o<len(b): 
        m=re.match(rb'[ -~]{3,20}(?=\0)',b[o:o+24]); return ' "%s"'%m[0].decode() if m else ''
    return ''
def body(a,n=600):
    r=[]; p=a; lit=set(); end=0
    while n:
        if p in lit: p+=2; continue
        w=W(p); t=sh2dis.dis(b,B,p,1)[0][16:]
        if w>>12==0xd: q=(p&~3)+4+(w&255)*4; v=L(q); lit|={q,q+2}; t=f'R{w>>8&15} = {v:08x}{S(v)}'
        elif w>>12==9: q=p+4+(w&255)*2; v=W(q); lit.add(q); t=f'R{w>>8&15} = w{v:04x}'
        r.append((p,w,t)); n-=1
        if w==0x000b: r.append((p+2,W(p+2),sh2dis.dis(b,B,p+2,1)[0][16:])); 
        if w==0x000b: break
        p+=2
    return r
if __name__=='__main__':
    c=sys.argv[2]
    if c=='callers':
        for v in sys.argv[3:]:
            v=int(v,16); R=[q for q in range(B,B+len(b)-3,4) if L(q)==v]; U=[]
            for q in R:
                for p in range(max(B,q-1024)&~1,q,2):
                    w=W(p)
                    if w>>12==0xd and (p&~3)+4+(w&255)*4==q: U.append(p)
            for p in range(B,0x60a6000,2):
                w=W(p)
                if w>>12==0xb and p+4+((w&0xfff)-(0x1000 if w&0x800 else 0))*2==v: U.append(p)
            print(f'{v:08x}',[f'{p:08x}' for p in sorted(U)])
    else:
        for p,w,t in body(int(c,16)): 
            if w!=9: print(f'{p:08x} {t}')
