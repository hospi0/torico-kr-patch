# -*- coding: utf-8 -*-
"""번역 → {디스크:{이름:[(시작,끝,[줄])]}}. 시각 = v3 받아쓰기. '/' = 쪽 나눔, '-' = 자막 없음(환청·감탄음). 같은 소리 파일은 두 디스크에 함께."""
import json,re,os,sys,wave,hashlib,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import subhook as h
HAL=re.compile('ご視聴|ご清聴|チャンネル登録|次回予告|最後まで')
MAXW=300
def segs(k): return [(s[0],s[1],s[2]) for s in json.load(open(f'work/asr3/{k}.v3.json',encoding='utf8'))['segs'] if s[2] and not HAL.search(s[2])]
def dur(k): w=wave.open(f'work/wav/{k}.wav'); return w.getnframes()/w.getframerate()
def norm(t): return re.sub(r'([,.!?…]) +(?=\S)',r'\1 ',t)
def lines(t):
    if h.width(t)<=MAXW-40: return [t]
    W=t.split(' '); b=None
    for i in range(1,len(W)):
        p,q=' '.join(W[:i]),' '.join(W[i:])
        a,c=h.width(p),h.width(q)
        if max(a,c)<=MAXW: s=abs(a-c)-(45 if p[-1] in ',.!?…' else 0); b=min(b,(s,p,q)) if b else (s,p,q)
    assert b,('줄 넘침',t,h.width(t)); return [b[1],b[2]]
def load():
    R=collections.OrderedDict()
    for K in 'AB':
        k=None
        for l in open(f'trans/ko_{K}_mov.txt',encoding='utf8'):
            l=l.rstrip('\n')
            if not l: continue
            if l[0]=='@': k=l[1:]; assert k not in R,k; R[k]=[]; continue
            t,x=l.split('|'); a,_,b=t.partition('-'); R[k].append((float(a),float(b) if b else None,x))
        for l in open(f'trans/ko_{K}_snd.txt',encoding='utf8'):
            t,x=l.rstrip('\n').split('|'); n,_,a=t.partition('@'); n=f'{K}_SOUND_{n}'; R.setdefault(n,[]).append((float(a or 0),None,x))
    return R
def build():
    R=load(); err=[]; out={}
    for k,L in R.items():
        S=segs(k); D=dur(k); have={round(a,1) for a,_,_ in L}; P=[]
        for s in S:
            if round(s[0],1) not in have and not(k.startswith('A_SOUND_Z0004') and 0) and not any(b and a-.3<=s[0]<b for a,b,_ in L): err.append(('번역 없음',k,s))
        for a,b,x in L:
            if x=='-': continue
            if b is None:
                m=[s for s in S if abs(s[0]-a)<.06]
                if m: a,b=m[0][0],m[0][1]
                elif '_SOUND_' in k and a==0: b=D
                else: err.append(('시각 없음',k,a,x)); continue
                if '_SOUND_' in k and not any(q[0]>a for q in L): b=max(b,D)
            P.append([a,b,x])
        P.sort(); Q=[]
        for i,(a,b,x) in enumerate(P):
            nx=P[i+1][0] if i+1<len(P) else D+.4; e=min(max(b+.5,a+1.1),nx,max(D,b)+.4); pg=x.split('/'); W=[len(re.sub(r'\W','',p))+2 for p in pg]; t=a; u=(min(b+.1,e)-a)/sum(W)
            for j,(p,w) in enumerate(zip(pg,W)): z=e if j==len(pg)-1 else t+w*u; Q.append((max(0,round(t*60)-3),round(z*60)-3 if z<e or i+1<len(P) and e==nx else round(z*60),lines(norm(p)))); t=z
        for i in range(len(Q)-1):
            if Q[i][1]>Q[i+1][0]: Q[i]=(Q[i][0],Q[i+1][0],Q[i][2])
        for q in Q:
            n=sum(len(l) for l in q[2]); d=(q[1]-q[0])/60
            if d<.45 or n/d>15: err.append(('빠름',k,round(q[0]/60,1),round(d,2),q[2]))
        out[k]=Q
    return out,err
def discs(out):
    import sd,csv
    N={}; F=[l.rstrip('\n').split('\t') for l in open('work/films.tsv',encoding='utf8')]; H=json.load(open('work/snd_md5.json')); by=collections.defaultdict(list)
    for q,m in H.items(): by[m].append(q)
    R={'A':{},'B':{}}
    for k,Q in out.items():
        if not Q: continue
        K,d,n=k.split('_',2); 
        for q in by[H[f'{K}:{d}/{n}']]: kk,p=q.split(':'); nm=p.split('/')[1]; assert nm not in R[kk] or R[kk][nm]==Q,(q,); R[kk][nm]=Q
    return R
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); o,e=build(); print(len(o),'파일',sum(map(len,o.values())),'쪽'); [print(x) for x in e]
    miss=[f[:-8] for f in os.listdir('work/asr3') if f.endswith('.v3.json') and f[:-8] not in o and segs(f[:-8])]; print('번역 파일 없는 말',miss)
