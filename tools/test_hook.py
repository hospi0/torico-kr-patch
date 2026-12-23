"""실제 바이트를 스테이트 램 위에서 돌려 검산(스테이트 값 그대로): python tools/test_hook.py"""
import sys,struct,numpy as np; sys.path[:0]=['tools']; sys.stdout.reconfigure(encoding='utf-8')
import subhook as h
from sh2sim import Mem,CPU
from PIL import Image
S={'NGAME_01':[(0,190,['이 여행을 언제까지 계속해야 하는 걸까']),(200,700,['잃어버린 내 기억은,','어디로 가야 찾을 수 있을까…'])],'B_0002':[(0,712,['조금은 진정하는 게 어떤가']),(712,900,['서두르지 않아도 금방 나갈 수 있네!']),(900,1600,['이 마을 경찰은 툭하면','나를 집어넣거든'])],'Q0001_13':[(0,520,['응? 저쪽에서 희미하게 찬 공기가…','기분 탓인가?'])],'B_0004':[(1560,1680,['이봐, 젊은이는 어떻게 됐나?'])]}
b,k=h.build('A',S); A0=open('work/A.BIN','rb').read(); RTS=0x600C000
def run(m,pc,sp,stop):
    rg={i:0xA0000000+i for i in range(16)}; rg.pop(15); rg[4]=0x6098B78; q=CPU(m,pc,rg,sp); q.pr=RTS; n=q.run(stop); 
    assert q.r[15]==sp and q.pr==RTS and q.r[4]==0x6098B78 and all(q.r[i]==rg[i] for i in range(8,15)),'레지스터'
    return n
def draw(m):
    v=m.regions[2][1]; a=0; fb=np.zeros((240,320),int); n=0
    while n<100:
        w=struct.unpack_from('>16H',v,a); n+=1
        if w[0]&0x8000: return fb,n
        j=w[0]>>12&7
        if a>=0x5000 and w[0]==0: W=(w[5]>>8)*8;H=w[5]&255; g=np.frombuffer(bytes(v[w[4]*8:w[4]*8+W*H*2]),'>u2').reshape(H,W); assert w[2]==0xA8; fb[w[7]:w[7]+H,w[6]:w[6]+W]=g
        a=w[1]*8 if j&3==1 else a+32
    raise Exception('명령표 끝 없음')
out=[]
for n,wsp in(('op',0x60fff48),('ig',None),('ig2',None),('vo',None)):
    H=bytearray(open(f'work/mem/{n}/WorkRAMH.bin','rb').read()); assert not any(H[h.EXT-0x6000000:0xFB000])
    for i in range(len(A0)):
        if b[i]!=A0[i]: assert H[0x10000+i]==A0[i]; H[0x10000+i]=b[i]
    H[h.EXT-0x6000000:h.EXT-0x6000000+len(b)-(h.EXT-0x6010000)]=b[h.EXT-0x6010000:]
    v=open(f'work/mem/{n}/VDP1_VRAM.bin','rb').read()[:0x80000]; v=bytes(np.frombuffer(v,'<u2').astype('>u2').tobytes())
    m=Mem(); m.map(0x6000000,H); m.map(0x25F80000,bytearray(0x200)); m.map(0x25C00000,v); m.map(0x25D00000,bytearray(32)); H=m.regions[0][1]
    # 루프 R15: 스택의 0601223C 복귀 자리에서 이름까지 거리로
    L=lambda a:struct.unpack_from('>I',H,a-0x6000000)[0]
    ra=max(a for a in range(0x60ffc00,0x6100000,4) if L(a)==0x6011fd8); sp=ra-16; nm=L(sp+24); s=bytes(H[nm-0x6000000:nm-0x6000000+9]).split(b'\0')[0].decode()
    ev=L(0x6036CBC)-L(0x60894A4); hook=L(0x60122cc); fin=L(0x6012810); assert hook==k['hook'] and fin==k['fin']
    keep=bytes(H); v0=bytes(m.regions[2][1]); mx=0; clo0=m.r16(k['CLO'])
    for el in [ev]+sorted({x+d for t0,t1,_ in S[s] for x in(t0,t1) for d in(-1,0,1) if x+d>=0}):
        m.w32(0x6036CBC,L(0x60894A4)+el); c=run(m,hook,sp,k['ORIG']); mx=max(mx,c); c2=run(m,hook,sp,k['ORIG']); fb,nc=draw(m)
        want=[p for p in S[s] if p[0]<=el<p[1]]; assert (fb>0).any()==bool(want),(n,el); assert m.r16(k['CLO'])==(clo0&~0x40 if want else clo0) 
        if want:
            r=np.zeros((240,320),int)
            for i,l in enumerate(want[0][2]):
                x=(320-h.width(l))//2; y=h.Y0+(i+2-len(want[0][2]))*16
                for ch in l: a_,g=h.glyph(ch); q=r[y:y+16,x:x+14]; q[:]=np.where(g>=2,np.where(g==3,0xFFFF,0xC210),np.where((g==1)&(q==0),0x8000,q)); x+=a_
            assert (r==fb).all(),(n,el)
        if el==ev: out.append((n,fb))
    print(n,s,'경과',ev,'최대 명령',mx,'반복',c2,'명령표',nc)
    # 켜진 채 닫기 → 원래대로
    t0=S[s][-1][0]; m.w32(0x6036CBC,L(0x60894A4)+t0); run(m,hook,sp,k['ORIG']); assert (draw(m)[0]>0).any(); run(m,fin,sp,k['CLOSE']); m.w32(0x6036CBC,struct.unpack_from('>I',keep,0x36CBC)[0])
    v1=bytes(m.regions[2][1]); d=[i for i in range(0,0x5000,2) if v0[i:i+2]!=v1[i:i+2]]; print('  닫은 뒤 명령표 차이',[hex(x) for x in d]); H2=bytearray(H); st=k['ST']-0x6000000; H2[st:st+32]=bytes(32)
    dd=[hex(0x6000000+i) for i in range(len(H2)) if H2[i]!=keep[i] and not sp-0x6000000-64<=i<sp-0x6000000]; assert not dd,dd[:9]
c=Image.new('RGB',(1300,980))
for i,(n,fb) in enumerate(out):
    bg=np.asarray(Image.open(f'work/v2_{n}_nbg0.png').convert('RGB').crop((0,0,320,240))).copy(); m_=fb>0; bg[m_]=np.stack([(fb>>s&31)*8 for s in(0,5,10)],2)[m_]; c.paste(Image.fromarray(bg.astype('u1')).crop((0,8,320,232)).resize((640,448),0),(i%2*650,i//2*460))
c.save('work/hook_view.png'); print('통과')
