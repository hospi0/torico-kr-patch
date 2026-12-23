"""목소리 세기는 있는데 받아쓰기 없는 구간 → 분리본·원음 각각 다시 받아쓰기 → work/gap.tsv"""
import os,json,wave,numpy as np,re,sys
from faster_whisper import WhisperModel
HAL=re.compile('ご視聴|ご清聴|チャンネル登録|次回予告|おやすみなさい|最後まで|ありがとうございました|初音|字幕')
def raw(k):
    w=wave.open(f'work/wav/{k}.wav'); r=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768; m=round(len(a)*16000/r); return np.interp(np.arange(m)*r/16000,np.arange(len(a)),a).astype(np.float32)
J=[]
for f in sorted(os.listdir('work/vocals')):
    k=f[:-4]
    if 'ADEMO' in k or 'CAST' in k or '_BGM' in k or 'RAW' in k: continue
    a=np.load('work/vocals/'+f); n=len(a)//800
    if n<4: continue
    e=np.sqrt((a[:n*800].reshape(n,800)**2).mean(1)); v=e>max(.006,e.max()*.06)
    d=json.load(open(f'work/asr3/{k}.v3.json',encoding='utf8')); cov=np.zeros(n+1,bool)
    for s in d['segs']:
        if s[2] and not HAL.search(s[2]): cov[max(0,int(s[0]*20)-6):int(s[1]*20)+8]=True
    g=v&~cov[:n]; S=[];i=0
    while i<n:
        if g[i]:
            j=i;last=i
            while j<n and j-last<14:
                if g[j]: last=j
                elif cov[j]: break
                j+=1
            if g[i:last+1].sum()>=5: S.append((i/20,(last+1)/20))
            i=j
        else: i+=1
    for s in S: J.append((k,*s))
print(len(J),'구간',sum(b-a for _,a,b in J),flush=True)
m=WhisperModel('large-v3',device='cuda',compute_type='float16'); o=open('work/gap.tsv','w',encoding='utf8'); C={}
for k,a,b in J:
    if k not in C: C={k:(np.load(f'work/vocals/{k}.npy'),raw(k))}
    R=[]
    for x in C[k]:
        y=x[max(0,int((a-.25)*16000)):int((b+.3)*16000)]; y=np.concatenate([np.zeros(3200,np.float32),y/max(1e-3,np.abs(y).max())*.8,np.zeros(4800,np.float32)])
        t=[(s.text.strip(),round(s.avg_logprob,2)) for s in m.transcribe(y,language='ja',beam_size=5,condition_on_previous_text=False)[0]]; R.append(' '.join(q[0] for q in t if not HAL.search(q[0]))+(f'({min(q[1] for q in t)})' if t else ''))
    o.write(f'{k}\t{a:.2f}\t{b:.2f}\t{R[0]}\t{R[1]}\n'); o.flush()
print('끝')
