"""후보 문장 점수: 모델 2 × (분리·원음) 합. 앞뒤 틀 고정, 같은 구간 안에서만 비교"""
import sys,math,numpy as np; sys.path.insert(0,'tools'); sys.argv=sys.argv[:1]+sys.argv[1:]
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer
from faster_whisper.audio import pad_or_trim
import wave
def raw(k):
    w=wave.open(f'work/wav/{k}.wav'); r=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768; n=round(len(a)*16000/r); return np.interp(np.arange(n)*r/16000,np.arange(len(a)),a).astype(np.float32)
J=[('B_MOV_BB_0004',267.6,272.2,'後ろの%s入れば、現世に戻れる。','紋章に 魔法陣に 門に 扉に 水に 泉に 光に 塔に 部屋に 面に 絵に 鏡に 蝶に 階段に'.split()),
('B_MOV_BB_0004',267.6,272.2,'後ろの紋章に%s。','入れば、現世に戻れる|入れば、元に戻れる|触れば、現世に戻れる|触れれば、現世に戻れる|入れ、現世に戻る|入れば、現世に戻る|入れば、元気に戻れる'.split('|')),
('B_MOV_BB_0004',239.7,248.2,'%s','僕たちがこの街に残された人たちを導く。彼らを現世に戻すのは君だ。|僕たちがこの街に残された人たちを導く。彼らを現世に戻すのはあなただ。|僕たちがこの街に残された人たちを導く。彼らを現世に戻すのは僕だ。|僕たちがこの街に残された人たちを導く。彼らを現世に戻すのはまだだ。|君がこの街に残された人たちを導く。彼らを現世に戻すのは君だ。|君がこの街に残された人たちを導くんだ。彼らを現世に戻すのは君だ。|フレッドがこの街に残された人たちを導く。彼らを現世に戻すのは君だ。|僕たちがこの街に残された人たちを導く。彼らを現世に導くのは君だ。|僕たちがこの街に残された人たちを導く。彼らを現世に導くのは僕だ。|僕たちがこの街に残された人たちを導く。彼らを現世に戻さなければ。|僕たちがこの街に残された人たちを導く。彼らを現世に戻すのが僕たちだ。|僕たちがこの街に残された人たちを導く。彼らを現世に戻すのは今だ。'.split('|')),
('B_MOV_BB_0004',245.6,248.2,'彼らを現世に%s。','戻すのは君だ|戻すのはあなただ|戻すのは僕だ|戻すのはまだだ|導くのは君だ|導くのはあなただ|戻すのは今だ|戻さなければ|戻すのが先だ|戻すのは私だ|戻すのは任せた|戻すのは頼んだ'.split('|')),
('B_MOV_BB_0004',254.8,265.4,'強い意志を持って、誰でも幸せに、自由に暮らせる街。%s。','亡くなったお父さん|亡くなったお父さんのためにも|亡くなったお父さんのために|それが亡くなったお父さんの願い|それが亡くなったお父さんのため|亡くなったお父さん達のために|きれいになったお父さん|さよなら、お父さん'.split('|')),
('B_MOV_BZ_0009',79.6,81.6,'%s','愚かな|愚か者|愚か者め|おのれ|うわあ|ううっ|おお|俺は|何|ザブー|石に'.split('|')),
('B_MOV_BZ_0009',51.4,59.7,'%s私たちは愚かなのかもしれん。行くぞ、ザブー。','あの女の言う通り、|あの女の言うと、|あの女の言うとおり|あの女の人、|あの女が言うように、'.split('|')),
('B_SOUND_BZ000402',0,3,'%sの塔から審判の塔へ行け。','3時 三時 惨事 参事 賛辞 三次 産児 山地 参次 三耳 三日 三の 真実 3つ'.split())]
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
