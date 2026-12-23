import sys,os; sys.path[:0]=['tools']
from gfx import *
d=sd.Disc('A'); o=Image.new('RGB',(1310,1600),(60,0,90)); 
for i,f in enumerate(T):
    b=d.file('SP/'+f); a=dec(f,b); n=text(f,a); e=enc(f,b,n,a); assert len(e)==len(b); n=dec(f,e); y=i//2*200; x=i%2*655; o.paste(Image.fromarray(a),(x,y)); o.paste(Image.fromarray(n),(x+325,y))
o.save('미리보기/글그림.png')
if len(sys.argv)>1:
  for f,ys,xs in(('T_WIN.32B',(8,11,12,13,14,40,76,77,78,79,80,81),(60,100,110,299)),('CD_B_IN.32B',(33,34,35,36,37,60,66,67,68,69,70),(100,140,200,235))):
    a=dec(f,d.file('SP/'+f)); print(f); [print(y,[tuple(int(v) for v in a[y,x]) for x in xs]) for y in ys]
