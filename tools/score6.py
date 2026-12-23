"""후보 문장 점수: 모델 2 × (분리·원음) 합. 앞뒤 틀 고정, 같은 구간 안에서만 비교"""
import sys,math,numpy as np; sys.path.insert(0,'tools'); sys.argv=sys.argv[:1]+sys.argv[1:]
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer
from faster_whisper.audio import pad_or_trim
import wave
def raw(k):
    w=wave.open(f'work/wav/{k}.wav'); r=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768; n=round(len(a)*16000/r); return np.interp(np.arange(n)*r/16000,np.arange(len(a)),a).astype(np.float32)
J=[('B_MOV_B1_0004',21.9,24.9,'彼女は月の街の%s。','レイ レイム レイン メイ レーム レイナ レイラ'.split()),
('B_MOV_B4_0004',3.1,8.9,'%sの言っていたことが本当なら、この実が幻を消してくれるはずだ。','レイ レイム レイン メイ レーム レイナ レイラ'.split()),
('B_MOV_B4_0004',3.1,8.9,'%sが言っていたことが本当なら、この実が幻を消してくれるはずだ。','レイ レイム レイン メイ レーム レイナ レイラ'.split()),
('B_MOV_B6_0002',19.5,21.0,'%sか。','レイ レイム レイン メイ レーム レイナ レイラ'.split())]
T_={}
for name in('large-v3','large-v2'):
    m=WhisperModel(name,device='cuda',compute_type='float16'); T=Tokenizer(m.hf_tokenizer,True,task='transcribe',language='ja')
    for i,(k,a,b,f,C) in enumerate(J):
        for x in(np.load(f'work/vocals/{k}.npy'),raw(k)):
            y=x[int(a*16000):int(b*16000)]; y=y/abs(y).max()*.9; F=m.feature_extractor(y); n=F.shape[-1]; e=m.encode(pad_or_trim(F,m.feature_extractor.nb_max_frames)); Q=[]
            for c in C:
                t=T.encode(f%c); p=m.model.align(e,T.sot_sequence,[t],min(n,3000))[0].text_token_probs[:len(t)]; Q.append(sum(math.log(max(q,1e-9)) for q in p))
            T_.setdefault(i,[]).append(Q)
for i,(k,a,b,f,C) in enumerate(J):
    print('##',k,a,f); S=np.array(T_[i])
    for j in np.argsort(-S.sum(0)): print('  %7.1f  %s  %s'%(S[:,j].sum(),' '.join('%.0f'%v for v in S[:,j]),C[j]))
