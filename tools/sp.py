"""SP 폴더 그림 → work/sp/*.png. 32B = 320×184 32비트(FF B G R), 16B = 15비트 색 낱장(가로는 후보), 256 = 팔레트 512B + 8비트"""
import sd,os,struct,numpy as np
from PIL import Image
os.makedirs('work/sp',exist_ok=True); seen={}
for k in 'AB':
    d=sd.Disc(k)
    for n,(l,z,x) in sorted(d.F.items()):
        if not n.startswith('SP/'): continue
        b=d.rd(l,z); f=n[3:]
        if seen.get(f)==b: continue
        seen[f]=b; o=f'work/sp/{k}_{f}.png'
        if f.endswith('32B') or f.endswith('.32'):
            a=np.frombuffer(b[:z//4*4],'u1').reshape(-1,4); w=320; h=len(a)//w; a=a[:w*h].reshape(h,w,4)[:,:,::-1][:,:,:3]
        elif f.endswith('16B'):
            v=np.frombuffer(b[:z//2*2],'>u2').astype(int); N=len(v)
            # 가로 후보: 줄 사이 차이가 가장 작은 8의 배수
            def cost(w): 
                m=v[:N//w*w].reshape(-1,w); return np.mean([np.abs((m[1:]>>s&31)-(m[:-1]>>s&31)).mean() for s in(0,5,10)])
            w=min((w for w in range(16,336,8) if N//w>=4),key=lambda w:cost(w)*(1 if N%w==0 else 1.5)); h=N//w; m=v[:w*h].reshape(h,w); a=np.stack([(m>>s&31)*8 for s in(0,5,10)],2)
        else:
            p=np.frombuffer(b[:512],'>u2').astype(int); m=np.frombuffer(b[512:],'u1'); w=320; h=len(m)//w; q=p[m[:w*h].reshape(h,w)]; a=np.stack([(q>>s&31)*8 for s in(0,5,10)],2)
        a=a.astype('u1').copy(); Image.fromarray(a).save(o); print(k,f,z,a.shape[1],a.shape[0],z-(w*h*(4 if '32' in f else 2 if '16B' in f else 1)))
