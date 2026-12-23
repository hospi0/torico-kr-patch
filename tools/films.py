"""모든 FILM 머리 → work/films.tsv (디스크·이름·LBA·크기·코덱·가로·세로·프레임·초·소리 채널/비트/압축/주파수·소리 초)"""
import struct,sd,collections
O=open('work/films.tsv','w',encoding='utf8'); C=collections.defaultdict(lambda:[0,0,0])
for k in 'AB':
    d=sd.Disc(k)
    for n,(l,z,x) in sorted(d.F.items()):
        h=d.rd(l,2048)
        if h[:4]!=b'FILM': continue
        H=struct.unpack_from('>I',h,4)[0]; h=d.rd(l,H); ver=h[8:12]
        p=16; V=S=None
        while p<H:
            t,ln=h[p:p+4],struct.unpack_from('>I',h,p+4)[0]
            if t==b'FDSC': cd=h[p+8:p+12]; hh,ww=struct.unpack_from('>II',h,p+12); bpp,ch,bit,cmp_=h[p+20:p+24]; rate,=struct.unpack_from('>H',h,p+24)
            if t==b'STAB':
                fq,cnt=struct.unpack_from('>II',h,p+8); E=[struct.unpack_from('>4I',h,p+16+16*i) for i in range(cnt)]
            p+=ln
        a=sum(e[1] for e in E if e[2]==0xffffffff); v=[e for e in E if e[2]!=0xffffffff]
        end=max(e[0]+e[1] for e in E)+H; vs=max([(e[2]&0x7fffffff)+e[3] for e in v],default=0)/(fq or 1)
        as_=a/(rate*ch*bit/8) if rate and ch else 0; cd=cd.decode('latin1').replace('\0','.') 
        O.write('\t'.join(map(str,(k,n,l,z,ver.decode('latin1'),cd,ww,hh,bpp,len(v),round(vs,2),ch,bit,cmp_,rate,round(as_,2),z-end)))+'\n')
        q=C[k,n.split('/')[0],ver,cd,ww,hh,bpp,ch,bit,cmp_,rate,'소리' if a else '무음']; q[0]+=1; q[1]+=vs; q[2]+=as_
for q,v in sorted(C.items()): print(*q,'|',v[0],'개 영상',round(v[1]),'초 소리',round(v[2]),'초')
