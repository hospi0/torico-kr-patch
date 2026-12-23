"""후보 문장 점수: 모델 2 × (분리·원음) 합. 앞뒤 틀 고정, 같은 구간 안에서만 비교"""
import sys,math,numpy as np; sys.path.insert(0,'tools'); sys.argv=sys.argv[:1]+sys.argv[1:]
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer
from faster_whisper.audio import pad_or_trim
import wave
def raw(k):
    w=wave.open(f'work/wav/{k}.wav'); r=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768; n=round(len(a)*16000/r); return np.interp(np.arange(n)*r/16000,np.arange(len(a)),a).astype(np.float32)
J=[('B_MOV_BB_0004',239.7,244.6,'%sこの街に残された人たちを%s','僕たちが、 僕が、 君が、 君たちが、 あなたが、 僕は、 私が、'.split()) ,
('B_MOV_BB_0004',239.7,244.6,'僕たちがこの街に残された人たちを%s','導く。|導くんだ。|導いて。|見つけて。|連れて。|助ける。|導こう。|頼む。'.split('|')),
('B_MOV_BB_0004',245.6,248.2,'%s現世に戻すのはあなただ。','彼らを|君が|彼らが|それを|皆を|みんなを|そして'.split('|'))]
J[0]=(J[0][0],J[0][1],J[0][2],'%sこの街に残された人たちを導く。',J[0][4])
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
