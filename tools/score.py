"""후보 문장별 whisper 점수(낱말 토큰 평균 로그확률) — 키 시작 끝 후보들"""
import sys,numpy as np,math
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer
from faster_whisper.audio import pad_or_trim
sys.stdout.reconfigure(encoding='utf-8')
m=WhisperModel('large-v3',device='cuda',compute_type='float16'); T=Tokenizer(m.hf_tokenizer,True,task='transcribe',language='ja')
J=[('B_SOUND_BZ000402',0,7.4,'%sの塔から審判の塔へ行け。そうすれば月の塔への道が開かれる。',['三時','3時','惨事','賛辞','大地','大気','三次','水','産児','山地','三の字','太陽','最後','光','この','参事','炎']),
('B_MOV_BB_0004',267.6,272.3,'%s、現世に戻れる。',['後ろの扉に入れば','後ろの門に入れば','後ろの光に入れば','後ろの部屋に入れば','後ろの泉に入れば','後ろの絵に入れば','その後ろに入れば','後ろの鏡に入れば','後ろの蝶に入れば','後ろの塔に入れば']),
('B_MOV_BZ_0009',51.6,58.3,'あの女の言う通り、私たちは%s。',['愚かなのかもしれない','終わるのかもしれない','行くべきではないのかもしれない'])]
for k,a,b,f,C in J:
    x=np.load(f'work/vocals/{k}.npy')[int(a*16000):int(b*16000)]; x=x/abs(x).max()*.9
    F=m.feature_extractor(x); n=F.shape[-1]; e=m.encode(pad_or_trim(F,m.feature_extractor.nb_max_frames)); R=[]
    for c in C:
        t=T.encode(f%c); r=m.model.align(e,T.sot_sequence,[t],min(n,3000)//1)[0]; p=r.text_token_probs[:len(t)]; R.append((sum(math.log(max(q,1e-9)) for q in p),c))
    print(k); [print('  %.1f %s'%q) for q in sorted(R,reverse=True)]
