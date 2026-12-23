"""실제 자막 전 쪽을 두 디스크 코드로 흉내: 스테이트(ig2) 램·스택에 그 디스크 A.BIN 을 얹고 이름·시계만 바꿔 쪽마다 그림을 기대값과 화소 대조"""
import sys,struct,numpy as np,multiprocessing as mp; sys.path[:0]=['tools']
import subhook as h,subs
from sh2sim import Mem,CPU
RTS=0x600C000
def draw(m):
    v=m.regions[2][1]; a=0; fb=np.zeros((240,320),int)
    for n in range(120):
        w=struct.unpack_from('>16H',v,a)
        if w[0]&0x8000: return fb
        if a>=0x5000 and w[0]==0: W=(w[5]>>8)*8;H=w[5]&255; g=np.frombuffer(bytes(v[w[4]*8:w[4]*8+W*H*2]),'>u2').reshape(H,W); fb[w[7]:w[7]+H,w[6]:w[6]+W]=g
        a=w[1]*8 if (w[0]>>12&3)==1 else a+32
    raise Exception('명령표 끝 없음')
def want(L):
    r=np.zeros((240,320),int)
    for i,l in enumerate(L):
        x=(320-h.width(l))//2; y=h.Y0+(i+2-len(L))*16
        for ch in l: a_,g=h.glyph(ch); q=r[y:y+16,x:x+14]; q[:]=np.where(g>=2,np.where(g==3,0xFFFF,0xC210),np.where((g==1)&(q==0),0x8000,q)); x+=a_
    return r
def job(t):
    K,names,b,k,D=t; bad=[]; mx=n=0
    H=bytearray(open('work/mem/ig2/WorkRAMH.bin','rb').read()); H0=bytes(H); L0=lambda a:struct.unpack_from('>I',H0,a-0x6000000)[0]
    ra=max(a for a in range(0x60ffc00,0x6100000,4) if L0(a)==0x6011fd8); sp=ra-16; nm=L0(sp+24)
    if K=='B': H[0x10000:0x10000+len(b)]=b
    else:
        A0=open('work/A.BIN','rb').read()
        for i in range(len(A0)):
            if b[i]!=A0[i]: H[0x10000+i]=b[i]
        H[h.EXT-0x6000000:h.EXT-0x6000000+len(b)-(h.EXT-0x6010000)]=b[h.EXT-0x6010000:]
    if K=='B' and nm<0x6010000+len(b) and nm>=0x6010000: nm=0x60FFE80; H[sp+24-0x6000000:sp+28-0x6000000]=struct.pack('>I',nm)
    v=bytes(np.frombuffer(open('work/mem/ig2/VDP1_VRAM.bin','rb').read()[:0x80000],'<u2').astype('>u2').tobytes())
    m=Mem(); m.map(0x6000000,H); m.map(0x25F80000,bytearray(0x200)); m.map(0x25C00000,v); m.map(0x25D00000,bytearray(32))
    def run(pc,stop):
        rg={i:0xA0000000+i for i in range(16)}; rg.pop(15); rg[4]=0x6098B78; q=CPU(m,pc,rg,sp); q.pr=RTS; c=q.run(stop); assert q.r[15]==sp and q.pr==RTS and q.r[4]==0x6098B78 and all(q.r[i]==rg[i] for i in range(8,15)),'레지스터'; return c
    st=int(k['START'],16) if isinstance(k['START'],str) else k['START']; ck=int(k['CLOCK'],16) if isinstance(k['CLOCK'],str) else k['CLOCK']; m.w32(st,1000)
    for s in names:
        e=s.encode()+b'\0'
        for i,c in enumerate(e): m.w8(nm+i,c)
        P=D[s]; m.w32(ck,1000); run(k['hook'],k['ORIG'])
        for j,(a,z,L) in enumerate(P):
            m.w32(ck,1000+a); mx=max(mx,run(k['hook'],k['ORIG'])); n+=1
            if not (draw(m)==want(L)).all(): bad.append((K,s,a))
        m.w32(ck,1000+P[-1][1]+1); run(k['hook'],k['ORIG'])
        if draw(m).any(): bad.append((K,s,'안 꺼짐'))
        run(k['fin'],k['CLOSE'])
    return bad,mx,n
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); D=subs.discs(subs.build()[0]); J=[]
    for K in 'AB':
        b,k=h.build(K,D[K]); open(f'work/new/{K}_A.BIN','wb').write(b); k={a:int(v,16) if isinstance(v,str) else v for a,v in k.items()}; N=sorted(D[K]); J+=[(K,N[i::7],b,k,D[K]) for i in range(7)]
    with mp.Pool(14) as p: R=p.map(job,J,1)
    print('쪽',sum(r[2] for r in R),'최대 명령',max(r[1] for r in R),'다름',[x for r in R for x in r[0]][:20])
