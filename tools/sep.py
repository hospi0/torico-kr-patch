r"""목소리만 분리(demucs htdemucs, GPU; d2 tools/sep.py 를 옮김) work/wav/*.wav → work/vocals/<키>.npy (16 kHz)"""
import os,wave,numpy as np,torch
from demucs.pretrained import get_model
from demucs.apply import apply_model
os.makedirs('work/vocals',exist_ok=True); m=get_model('htdemucs'); m.eval()
def rs(a,r,t):
    n=len(a); k=round(n*t/r); F=np.fft.rfft(a); G=np.zeros(k//2+1,F.dtype); q=min(len(F),len(G)); G[:q]=F[:q]; return (np.fft.irfft(G,k)*k/n).astype(np.float32)
for f in sorted(os.listdir('work/wav')):
    d='work/vocals/'+f[:-4]+'.npy'
    if os.path.exists(d): continue
    w=wave.open('work/wav/'+f); r=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
    if len(a)<r*.2 or np.abs(a).max()<.005: np.save(d,np.zeros(1,np.float32)); continue
    x=rs(a,r,44100); 
    with torch.no_grad(): s=apply_model(m,torch.from_numpy(np.stack([x,x]))[None],device='cuda',split=True,overlap=.25)[0]
    np.save(d,rs(s[m.sources.index('vocals')].mean(0).cpu().numpy(),44100,16000))
print('끝')
