"""영상마다 고른 장면을 한 장에 — sheet.py <출력.png> <장수> <디스크:이름> ..."""
import sys,sd,subprocess,glob,io
from PIL import Image,ImageDraw
import os; V=f'work/_v{os.getpid()}.cpk'
FF=glob.glob('C:/claude/utils/ffmpeg*/bin/ffmpeg.exe')[0]; o,c=sys.argv[1],int(sys.argv[2]); D={}
R={l.split('\t')[0]+':'+l.split('\t')[1]:l.split('\t') for l in open('work/films.tsv',encoding='utf8')}; I=[]
for a in sys.argv[3:]:
    k,n=a.split(':'); D.setdefault(k,sd.Disc(k)); t=float(R[a][10]); open(V,'wb').write(D[k].file(n))
    r=subprocess.run([FF,'-v','error','-i',V,'-vf',f'fps={c/max(t,.1)}:round=up,scale=192:110','-frames:v',str(c),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    for i in range(len(r)//(192*110*3)): I.append((f'{n[4:]} {i*t/c:.0f}초',Image.frombytes('RGB',(192,110),r[i*63360:i*63360+63360])))
W=8; M=Image.new('RGB',(W*196,(len(I)+W-1)//W*124),(50,50,80)); d=ImageDraw.Draw(M)
for i,(n,a) in enumerate(I): x,y=i%W*196,i//W*124; M.paste(a,(x,y+12)); d.text((x,y),n,fill='yellow')
M.save(o); print(M.size)
