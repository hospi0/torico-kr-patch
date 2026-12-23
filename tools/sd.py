"""월화몽환담 토리코(새턴 JP 2장) 원본 읽기 전용. Disc('A').F = {경로:(LBA,크기,[XA 정보])}"""
import struct,sys
D='D:/hospi/My Documents/한글패치/SS/ss/'; N={'A':'Gekka Mugentan Torico (Japan) (Disc A) (Kyouchou-hen) (2M)','B':'Gekka Mugentan Torico (Japan) (Disc B) (Houkai-hen) (2M)'}
class Disc:
    def __init__(s,k): 
        s.f=open(f'{D}{N[k]}/{N[k]}.bin','rb'); s.F={}; p=s.rd(16,2048); assert p[1:6]==b'CD001'; s.pvd=p
        T=[(*struct.unpack_from('<I',p,158),*struct.unpack_from('<I',p,166),'')]
        while T:
            l,z,n=T.pop(); b=s.rd(l,z)
            for i in range(0,z,2048):
                q=i
                while q<min(i+2048,z) and b[q]:
                    a,c=struct.unpack_from('<I',b,q+2)[0],struct.unpack_from('<I',b,q+10)[0]; m=b[q+33:q+33+b[q+32]]
                    if b[q+25]&2:
                        if m not in(b'\0',b'\1'): T.append((a,c,n+m.decode('ascii','replace')+'/'))
                    else: s.F[n+m.decode('ascii','replace').split(';')[0]]=(a,c,b[q+33+b[q+32]:q+b[q]].hex())
                    q+=b[q]
    def raw(s,l,n=1): s.f.seek(l*2352); return s.f.read(2352*n)
    def rd(s,l,z): 
        n=(z+2047)//2048; r=s.raw(l,n); O=[i*2352+(24 if r[i*2352+15]==2 else 16) for i in range(n)]; return b''.join([r[o:o+2048] for o in O])[:z]
    def file(s,f): return s.rd(*s.F[f][:2])
if __name__=='__main__':
    for k in 'AB':
        d=Disc(k); print(k,d.rd(0,256)[:0xf0]); print(len(d.F),sum(v[1] for v in d.F.values()))
        for n,(l,z,x) in sorted(d.F.items(),key=lambda t:t[1][0]): print(f'{l:7} {z:10} {n} {x} {d.rd(l,16).hex()}')
