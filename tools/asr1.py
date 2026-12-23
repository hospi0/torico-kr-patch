"""1차 받아쓰기(말소리 유무 가리기용) — work/wav/*.wav → work/asr1.tsv (이름 시작 끝 글 확률 무음확률). 위스퍼 large-v3, 있는 줄 건너뜀"""
import os,sys,wave,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('large-v3',device='cuda',compute_type='float16'); P='work/asr1.tsv'; done=set()
if os.path.exists(P): done={l.split('\t')[0] for l in open(P,encoding='utf8')}
O=open(P,'a',encoding='utf8')
def load(p):
    w=wave.open(p); r=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768; n=len(a); m_=round(n*16000/r)
    F=np.fft.rfft(a); G=np.zeros(m_//2+1,F.dtype); k=min(len(F),len(G)); G[:k]=F[:k]; return (np.fft.irfft(G,m_)*m_/n).astype(np.float32)
for f in sorted(os.listdir('work/wav')):
    n=f[:-4]
    if n in done: continue
    s,_=m.transcribe(load('work/wav/'+f),language='ja',beam_size=5,vad_filter=False,condition_on_previous_text=False)
    L=[(x.start,x.end,x.text.strip(),x.avg_logprob,x.no_speech_prob) for x in s] or [(0,0,'',0,1)]
    for x in L: O.write(f'{n}\t{x[0]:.2f}\t{x[1]:.2f}\t{x[2]}\t{x[3]:.2f}\t{x[4]:.2f}\n')
    O.flush()
print('끝')
