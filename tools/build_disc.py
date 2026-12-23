"""work/new → work/<A|B>_kr.bin: A.BIN 늘려 쓰기 + 바로 뒤 BGM 파일을 빈 구역으로 옮김 + SP 그림. 되읽기·범위 밖 검산. python tools/build_disc.py A|B"""
import sys,os,shutil,struct,hashlib; sys.path[:0]=['tools']; import sd,cdmode1
K=sys.argv[1]; sys.stdout.reconfigure(encoding='utf-8'); D=sd.Disc(K); SRC=D.f.name; OUT=f'work/{K}_kr.bin'
MOVE={'A':(['SOUND/K01.MAP','SOUND/K01.BGM'],281482),'B':(['SOUND/B01.BGM','SOUND/B01.MAP'],282521)}[K]; EMPTY=300
W={}; sec=lambda l: W.setdefault(l,bytearray(D.raw(l)))
def put(l,b):
    for i in range((len(b)+2047)//2048): s=sec(l+i); assert s[15]==1,(l+i,'모드'); s[16:2064]=b[i*2048:i*2048+2048].ljust(2048,b'\0')
p,z,n=16,0,0
def dirs():   # (경로, 목차 LBA, 크기)
    T=[('',*struct.unpack_from('<I',D.pvd,158),*struct.unpack_from('<I',D.pvd,166))]; O=[]
    while T:
        n,l,z=T.pop(); O.append((n,l,z)); b=D.rd(l,z)
        for i in range(0,z,2048):
            q=i
            while q<i+2048 and b[q]:
                m=b[q+33:q+33+b[q+32]]
                if b[q+25]&2 and m not in(b'\0',b'\1'): T.append((n+m.decode()+'/',struct.unpack_from('<I',b,q+2)[0],struct.unpack_from('<I',b,q+10)[0]))
                q+=b[q]
    return O
def record(path,lba=None,size=None):
    d,f=(path.rsplit('/',1) if '/' in path else ('',path)); d=d+'/' if d else ''; hit=0
    for n,l,z in dirs():
        if n!=d: continue
        for i in range(z//2048):
            s=sec(l+i); q=16
            while q<2064 and s[q]:
                if bytes(s[q+33:q+33+s[q+32]]).split(b';')[0]==f.encode():
                    if lba is not None: s[q+2:q+10]=struct.pack('<I',lba)+struct.pack('>I',lba)
                    if size is not None: s[q+10:q+18]=struct.pack('<I',size)+struct.pack('>I',size)
                    hit+=1
                q+=s[q]
    assert hit==1,(path,hit)
exp={}
end=MOVE[1]+EMPTY; assert not any(l<end and l+(z+2047)//2048>MOVE[1] for l,z,_ in D.F.values()),'빈 구역에 파일'
for l in range(MOVE[1],end): r=D.raw(l); assert r[15]==1 and not any(r[16:2064]),l
assert end<=struct.unpack_from('<I',D.pvd,80)[0]
t=MOVE[1]
for f in MOVE[0]: l,z,_=D.F[f]; b=D.file(f); put(t,b); record(f,lba=t); exp[f]=(t,b); print('옮김',f,l,'→',t); t+=(z+2047)//2048
assert t<=end; b=open(f'work/new/{K}_A.BIN','rb').read(); l,z,_=D.F['A.BIN']; m=(len(b)+2047)//2048
own=[f for f,(a,c,_) in D.F.items() if f!='A.BIN' and a<l+m and a+(c+2047)//2048>l]; assert set(own)<=set(MOVE[0]),own
put(l,b); record('A.BIN',size=len(b)); exp['A.BIN']=(l,b)
for f in os.listdir(f'work/new/{K}'):
    q='SP/'+f[3:]; b=open(f'work/new/{K}/{f}','rb').read(); l,z,_=D.F[q]; assert len(b)==z,q; put(l,b) if z%2048==0 else put(l,b+D.rd(l,(z+2047)//2048*2048)[z:]); exp[q]=(l,b)
ch={}
for l,s in W.items():
    if bytes(s)!=D.raw(l): ch[l]=bytes(cdmode1.fix(s))
ok,bad=cdmode1.verify(SRC,sorted(ch)[:60]); print('원본 섹터 규약',ok,bad); assert not bad
shutil.copyfile(SRC,OUT)
with open(OUT,'r+b') as f:
    for l,s in ch.items(): f.seek(l*2352); f.write(s)
class N(sd.Disc):
    pass
sv=sd.D,sd.N; ob=open
import builtins; builtins.open=lambda p,*a,**k: ob(OUT if p==SRC else p,*a,**k); E=sd.Disc(K); builtins.open=ob; assert E.f.name==OUT
nb=0; assert set(E.F)==set(D.F)
for f,(l,z,x) in D.F.items():
    if f in exp:
        if E.F[f][0]!=exp[f][0] or E.file(f)!=exp[f][1]: nb+=1; print('다름',f)
    elif E.F[f]!=(l,z,x): nb+=1; print('목차 다름',f)
a=ob(SRC,'rb'); b=ob(OUT,'rb'); i=w=0; ha=hashlib.md5(); hb=hashlib.md5()
while 1:
    x=a.read(2352*1024); y=b.read(2352*1024)
    if not x: break
    ha.update(x); hb.update(y)
    if x!=y: w+=sum(x[k:k+2352]!=y[k:k+2352] and i+k//2352 not in ch for k in range(0,len(x),2352))
    i+=1024
print(K,'바뀐 섹터',len(ch),'파일',len(exp),'되읽기 다름',nb,'범위 밖',w,'크기 같음',os.path.getsize(SRC)==os.path.getsize(OUT)); assert not nb and not w
print(K,'원본md5',ha.hexdigest(),'패치md5',hb.hexdigest())
