"""소리 있는 FILM → work/wav/<디스크>_<폴더>_<이름>.wav (공통 이름은 A 것만). 머리의 덩어리 표대로 직접 이어 붙임(압축 없음, s16be, 2채널이면 덩어리마다 왼쪽 반·오른쪽 반)."""
import struct,sd,os,array,wave,hashlib,collections
os.makedirs('work/wav',exist_ok=True); H={}; D=collections.defaultdict(list)
R=[l.rstrip('\n').split('\t') for l in open('work/films.tsv',encoding='utf8')]; disc={k:sd.Disc(k) for k in 'AB'}; pk=[]
for r in R:
    if r[11]=='0': continue
    b=disc[r[0]].file(r[1]); h=struct.unpack_from('>I',b,4)[0]; n=struct.unpack_from('>I',b,60)[0]; o=[array.array('h') for _ in range(int(r[11]))]
    for i in range(n):
        p,z,a,c=struct.unpack_from('>4I',b,64+16*i)
        if a!=0xffffffff: continue
        q=b[h+p:h+p+z]; m=len(q)//len(o)
        for j,x in enumerate(o): y=array.array('h',q[j*m:j*m+(m&~1)]); y.byteswap(); x.extend(y)
    w=o[0] if len(o)==1 else array.array('h',[(s+t)//2 for s,t in zip(*o)])
    k=hashlib.md5(w.tobytes()).hexdigest(); D[k].append(r[0]+':'+r[1])
    if len(D[k])>1: continue
    f=wave.open(f"work/wav/{r[0]}_{r[1].replace('/','_')}.wav",'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(int(r[14])); f.writeframes(w.tobytes()); f.close()
    pk.append((max(map(abs,w[::7]),default=0),r[1],len(w)/int(r[14])))
print('다른 소리',len(D),'같은 소리 묶음',[v for v in D.values() if len(v)>1][:20]); print('초',round(sum(x[2] for x in pk)),'거의 무음',[x[1] for x in pk if x[0]<300])
