"""고른 구간을 원음·분리본으로 다시: 키:시작:끝 ..."""
import sys,wave,numpy as np
from faster_whisper import WhisperModel
sys.stdout.reconfigure(encoding='utf-8'); m=WhisperModel('large-v3',device='cuda',compute_type='float16')
def raw(k):
    w=wave.open(f'work/wav/{k}.wav'); r=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768; n=round(len(a)*16000/r); return np.interp(np.arange(n)*r/16000,np.arange(len(a)),a).astype(np.float32)
for q in sys.argv[1:]:
    k,a,b=q.split(':'); a,b=float(a),float(b)
    for t,x in(('분리',np.load(f'work/vocals/{k}.npy')),('원음',raw(k))):
        y=x[int(a*16000):int(b*16000)]; L=m.transcribe(y/abs(y).max()*.9,language='ja',initial_prompt='月花霧幻譚。月の街、紅の土、ゴードン様、ザブー、ジェイド、レイム、メグ、ルイス、グレイ、現世、幻覚、崩壊。',vad_filter=True,vad_parameters=dict(min_silence_duration_ms=350),condition_on_previous_text=False)[0]
        print(k,t,' / '.join(f'{s.start+a:.1f}-{s.end+a:.1f} {s.text}' for s in L))
