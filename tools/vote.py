"""흐린 구간: 모델 × 소리 처리별 받아쓰기 표. python tools/vote.py 모델 (구간 = work/vote_in.tsv 키 시작 끝)"""
import sys,wave,numpy as np,subprocess,collections
from faster_whisper import WhisperModel
M={'v3':'large-v3','v2':'large-v2','ko':'kotoba-tech/kotoba-whisper-v2.0-faster'}
FF='C:/claude/utils/ffmpeg-9.0.1-essentials_build/bin/ffmpeg.exe'
def raw(k):
    w=wave.open(f'work/wav/{k}.wav'); r=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768; n=round(len(a)*16000/r); return np.interp(np.arange(n)*r/16000,np.arange(len(a)),a).astype(np.float32)
def fx(x,f): return np.frombuffer(subprocess.run([FF,'-v','error','-f','f32le','-ar','16000','-ac','1','-i','-','-af',f,'-f','f32le','-'],input=x.astype('<f4').tobytes(),capture_output=True,check=True).stdout,'<f4')
t=sys.argv[1]; m=WhisperModel(M[t],device='cuda',compute_type='float16'); o=open(f'work/vote_{t}.tsv','w',encoding='utf8')
for l in open('work/vote_in.tsv',encoding='utf8'):
    k,a,b=l.split()[:3]; a,b=float(a),float(b); v=np.load(f'work/vocals/{k}.npy'); r=raw(k)
    for pad in(.15,.6):
        for n,x,f in(('분리',v,None),('원음',r,None),('분리느림',v,'atempo=0.8'),('원음잡음',r,'highpass=f=120,afftdn=nr=18,speechnorm=e=8'),('분리고름',v,'speechnorm=e=10')):
            y=x[int(max(0,a-pad)*16000):int((b+pad)*16000)]; y=y/max(1e-3,abs(y).max())*.85
            if f: y=fx(y,f)
            y=np.concatenate([np.zeros(4800,np.float32),y,np.zeros(8000,np.float32)])
            S=list(m.transcribe(y,language='ja',beam_size=5,condition_on_previous_text=False,temperature=0)[0]); o.write('\t'.join([k,str(a),n,str(pad),''.join(s.text.strip() for s in S),'%.2f'%min([s.avg_logprob for s in S],default=0)])+'\n')
