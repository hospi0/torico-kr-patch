# -*- coding: utf-8 -*-
"""SP 그림 한글화 → work/new/<A|B>/SP_<이름> (크기 그대로) + 미리보기/그림.png"""
import sys,os,numpy as np; sys.path[:0]=['tools']
from PIL import Image,ImageDraw,ImageFont
import sd
G='C:/claude/utils/font/nanum-gothic/NanumGothicBold.ttf'; M='C:/claude/utils/font/nanum-myeongjo/'; M+=[x for x in os.listdir(M) if x.endswith('ExtraBold.ttf') or x.endswith('Bold.ttf')][0]
Y='C:/claude/utils/font/yeonsung/YeonSung-Regular.ttf'; K=8
def dec(f,b):
    if f.endswith('32B'): return np.frombuffer(b,'u1').reshape(-1,320,4)[:,:,:0:-1].copy()
    W={'B_B_SEL1.16B':120,'B_B_SEL2.16B':120,'C_DD2.16B':184,'C_DD3.16B':184}[f]; v=np.frombuffer(b,'>u2').astype(int).reshape(-1,W); return np.stack([(v>>s&31)*8 for s in(0,5,10)],2).astype('u1')
def enc(f,b,a,old):
    ch=(a!=old).any(2)
    if f.endswith('32B'): o=np.frombuffer(b,'u1').reshape(-1,320,4).copy(); o[:,:,1:][ch]=a[ch][:,::-1]; return o.tobytes()
    o=np.frombuffer(b,'>u2').reshape(ch.shape).copy(); q=a.astype(int)>>3; v=0x8000|q[:,:,2]<<10|q[:,:,1]<<5|q[:,:,0]; bg=np.frombuffer(b,'>u2')[0]; v=np.where(a.sum(2)<24,bg,v); o[ch]=v[ch]; return o.astype('>u2').tobytes()
def mask(t,font,px,w,h,x,yc,sx=1.0):
    f=ImageFont.truetype(font,int(px*K)); im=Image.new('L',(w*K,h*K)); d=ImageDraw.Draw(im); t0,b0=f.getbbox('뷁')[1],f.getbbox('뷁')[3]; d.text((x*K,yc*K-(t0+b0)/2),t,font=f,fill=255); return np.asarray(im.resize((w,h),Image.BOX)).astype(float)/255,f.getlength(t)/K
def bands(a):
    r=(a.max(2)>60).any(1); o=[]; s=None
    for y,v in enumerate(list(r)+[False]):
        if v and s is None: s=y
        if not v and s is not None:
            if o and s-o[-1][1]<2: o[-1][1]=y
            else: o.append([s,y])
            s=None
    return [b for b in o if b[1]-b[0]>=6]
T={
'B_B_SELM.32B':(G,12,'c',['백업 RAM을 선택해 주세요']),
'B_B_SEL1.16B':(G,12,'c',['본체 RAM','카트리지 RAM']),'B_B_SEL2.16B':(G,12,'c',['본체 RAM','카트리지 RAM']),
'B_E_CONN.32B':(G,12,'l',['백업 장치가','연결되어 있지 않습니다.','백업 장치를 연결하고','다시 시도해 주세요.']),
'B_E_HATE.32B':(G,12,'l',['백업 오류','원인 불명']),
'B_E_MEMM.32B':(G,12,'l',['새로운 기억을 저장할','빈 용량이 없습니다.','새로운 기억을 저장하려면','8블록의 빈 용량이 필요합니다.','SEGA SATURN 본체의','저장 데이터 관리 화면에서','다른 게임의 기록을 지우거나','카트리지 RAM에 복사한 뒤','게임을 다시 시작해 주세요.']),
'B_E_READ.32B':(G,12,'l',['기록을 제대로','읽어 들이지 못했습니다.','이 기록으로는','게임을 시작할 수 없습니다.']),
'B_E_UNF1.32B':(G,12,'l',['본체 RAM의 백업','준비가 아직 되어 있지 않습니다.','SEGA SATURN 본체의','저장 데이터 관리 화면에서','모든 기록을 지워 주세요.','(초기화해 주세요)']),
'B_E_UNF2.32B':(G,12,'l',['카트리지 RAM의 백업','준비가 아직 되어 있지 않습니다.','SEGA SATURN 본체의','저장 데이터 관리 화면에서','모든 기록을 지워 주세요.','(초기화해 주세요)']),
'B_E_UNFO.32B':(G,12,'l',['준비가 아직 되어 있지 않습니다.','SEGA SATURN 본체의','저장 데이터 관리 화면에서','모든 기록을 지워 주세요.','(초기화해 주세요)']),
'B_E_WRIT.32B':(G,12,'l',['기록을 제대로','저장하지 못했습니다.','다시 한번 시도해 주세요.']),
'C_DD1.32B':(M,13,'l',['「붕괴편」을 시작하는 데이터가 있습니다.','이대로 「흉조편」을 시작하면','「붕괴편」을 시작하는 데이터는 사라집니다.','그래도 「흉조편」을 시작하시겠습니까?']),
'C_DD2.16B':(M,13,'c',['시작한다','「붕괴편」 디스크로 교체한다']),'C_DD3.16B':(M,13,'c',['시작한다','「붕괴편」 디스크로 교체한다']),
'C_DU.32B':(M,13,'l',['이 디스크는 「붕괴편」입니다.','이 디스크로 시작할 수 있는 기록이 없습니다.','「흉조편」 디스크로 바꿔 넣어 주세요.'])}
def text(f,a):
    font,px,al,L=T[f]; B=bands(a); assert len(B)==len(L),(f,B); h,w=a.shape[:2]; o=np.zeros_like(a); X=[np.where((a[p:q].max(2)>60).any(0))[0][0] for p,q in B]; X=[min(X) if v-min(X)<6 else v for v in X]
    for (y0,y1),t,xl in zip(B,L,X):
        s=a[y0:y1]; col=np.percentile(s[s.max(2)>60],97,axis=0) if 1 else 0; xs=np.where((s.max(2)>60).any(0))[0]; _,W=mask(t,font,px,8,8,0,4)
        x=(w-W)/2 if al=='c' else min(xl,w-W-3); assert x>=1 and x+W<=w,(f,t,W); m,_=mask(t,font,px,w,h,x,min(max((y0+y1)/2,7.5),h-7.5)); assert not m[0].any() and not m[-1].any(),(f,t)
        m=np.clip(m*1.25,0,1); o=np.maximum(o,(m[:,:,None]*col)).astype('u1')
    return o
def logo_mask(w,h,X,yt,yb,drip,S):
    """세로로 늘인 붓글씨 5자 + 아래로 흐르는 가는 획. X=(왼끝,오른끝)"""
    KK=8; big=np.zeros((h*KK,w*KK)); cw=(X[1]-X[0])/5; g=np.zeros((h,w)); f=ImageFont.truetype(Y,400)
    P={'월':[.80],'화':[.70],'무':[.52],'환':[.69],'담':[.72]}; D=[.8,1,.95,.55,1]
    for i,c in enumerate('월화무환담'):
        b=f.getbbox(c); im=Image.new('L',(b[2]-b[0],b[3]-b[1])); ImageDraw.Draw(im).text((-b[0],-b[1]),c,font=f,fill=255)
        W=int(cw*.94*KK); H=int((yb-yt)*KK); im=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(float)/255; x=int((X[0]+cw*(i+.03))*KK); y=int(yt*KK)
        big[y:y+H,x:x+W]=np.maximum(big[y:y+H,x:x+W],im)
        for p in P[c]:
            cx=int(W*p); col=im[:, max(0,cx-int(W*.05)):cx+int(W*.05)]; 
            # 아래 끝에서 가장 가까운 획 자리
            cols=[(np.where(im[:,k]>.5)[0].max(),k) for k in range(int(W*(p-.12)),int(W*min(.98,p+.12))) if (im[:,k]>.5).any()]; ye,cx=max(cols); L=int(drip*D[i]*KK)
            for t in range(-int(.12*H),L):
                r=S*KK*(1.0-.62*max(0,t)/L) ; r=max(r,.32*KK); yy=y+ye+t
                if yy<h*KK: big[yy,int(x+cx-r):int(x+cx+r)]=1
        x0=X[0]+cw*i
        for xx in range(int(x0),int(x0+cw)+1):
            if xx<w: g[:,xx]=np.clip((xx-x0)/cw,0,1)
    return big.reshape(h,KK,w,KK).mean((1,3)),g
def grow(m,n=1):
    for _ in range(n): p=np.pad(m,1); m=p[1:-1,1:-1]|p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:]
    return m
def torico(o,a,b):
    """가는 획에 잘린 TORICO 를 같은 자리·색으로 다시 씀"""
    y0,y1,x0,x1=b; r=a[y0:y1,x0:x1].astype(int); red=(r[:,:,0]-r[:,:,1:].max(2)>45); ys=np.where(red.any(1))[0]; xs=np.where(red.any(0))[0]; Y0,Y1,X0,X1=y0+ys[0],y0+ys[-1]+1,x0+xs[0],x0+xs[-1]+1
    c=np.percentile(r[red],80,axis=0); f=ImageFont.truetype('C:/Windows/Fonts/timesbd.ttf',200); W=(X1-X0)*8; H=(Y1-Y0)*8; im=Image.new('L',(W,H)); n=[1.05,1.1,1.1,.62,1.05,1.1]; u=W/(sum(n)+5*.16); p=0
    for ch,q in zip('TORICO',n): bb=f.getbbox(ch); g=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1])); ImageDraw.Draw(g).text((-bb[0],-bb[1]),ch,font=f,fill=255); im.paste(g.resize((int(q*u),H),Image.LANCZOS),(int(p),0)); p+=(q+.16)*u
    m=np.asarray(im.resize((X1-X0,Y1-Y0),Image.BOX)).astype(float)/255; z=o[y0:y1,x0:x1]; z[(z[:,:,0].astype(int)-z[:,:,1]>14)|(z.max(2)<40)]=0; q=o[Y0:Y1,X0:X1]; o[Y0:Y1,X0:X1]=np.maximum(q,(m[:,:,None]*c)).astype('u1'); return o
def title(f,a):
    """로고 다섯 자 → 월화무환담, 편 이름 / 디스크 교체 글"""
    import cv2
    o=a.copy(); h,w=a.shape[:2]; I=a.astype(int); mx=I.max(2); sat=mx-I.min(2); sm=f.startswith('CD_'); m=np.zeros((h,w),bool)
    if not sm:
        X=(108,297); yt,yb,drip,S=18,83,31,1.15; xs=np.arange(w)[None]; orn=(sat>90)&(xs<113)
        m[17:76,103:297]=True; m[80:95,103:300]=True; m&=~orn; o[m]=0
        g=[x for x in range(113,296) if (np.abs(I[77:79,x]-[[181,0,40],[178,0,42]]).max()<12)]; col=np.median(a[76:80][:,g],axis=1).astype('u1')
        for x in range(103,299):
            if not orn[76:80,x].all() or x>108: o[76:80,x]=col
        dm=np.zeros((h,w),bool); dm[95:122,104:300]=((sat<40)&(mx>14))[95:122,104:300]; dm=grow(dm)&~((sat>120)); dm[:95]=False; o=np.where((dm&((np.arange(h)[:,None]<96)|(np.arange(h)[:,None]>105)))[:,:,None],0,o).astype('u1')
        tm=dm.copy(); tm[:96]=False; tm[106:]=False; o=cv2.inpaint(o,tm.astype('u1')*255,1.5,cv2.INPAINT_NS)
    else:
        X=(140,234); yt,yb,drip,S,RL=38,71,16,.7,(66,70); xs=np.arange(w)[None]; orn=(I[:,:,0]>120)&(sat>90)&(xs<142); g=[x for x in range(130,237) if I[68,x,0]>195 and sat[68,x]>150]; col=np.median(a[RL[0]:RL[1]][:,g],axis=1).astype('u1')
        k=np.zeros((h,w),bool); k[38:66,137:203]=True; o[k&~orn]=0
        m[38:66,203:238]=((sat<38)&(mx>70))[38:66,203:238]; m=grow(m,2); m[:, 238:]=False; m[66:]=False; m[:37]=False; m[:,:203]=False; o=cv2.inpaint(o,m.astype('u1')*255,3,cv2.INPAINT_TELEA)
        z=o[37:66,203:234]; zi=z.astype(int); zs=zi.max(2)-zi.min(2); z[zs>70]=(26,19,18); r=np.arange(37,66)[:,None]; z[(r>58)&(zs<28)&(zi.max(2)>40)]=(0,0,0)
        for y in range(0,4): o[RL[0]+y,137:236][~orn[RL[0]+y,137:236]]=col[y]
        lo=np.zeros((h,w),bool); lo[70:92,134:240]=((sat<45)&(mx>8))[70:92,134:240]; o[lo]=0
        ye=(I[:,:,0]>110)&(I[:,:,1]>110)&(I[:,:,2]<I[:,:,1]-60); ye[:94]=False; ye[112:]=False; yb_=np.where(ye.any(1))[0]; ym=grow(ye,2); o=cv2.inpaint(o,ym.astype('u1')*255,3,cv2.INPAINT_TELEA)
        s='「붕괴편」 디스크를 넣어 주세요' if '_B_' in f else '「흉조편」 디스크를 넣어 주세요'; _,W=mask(s,M,15,8,8,0,4); tm,_=mask(s,M,15,w,h,160-W/2,(yb_[0]+yb_[-1]+1)/2); tm=np.clip(tm*1.3,0,1); sh=grow(tm>.25); o[sh&(tm<.05)]=0; o=(o*(1-tm[:,:,None])+np.array([240,255,0])*tm[:,:,None]).astype('u1')
    o=torico(o,a,(96,105,182,301) if not sm else (77,84,175,238))
    lm,gr=logo_mask(w,h,X,yt,yb,drip,S); lm=np.clip(lm*1.15,0,1); shade=np.stack([255-gr*125]*3,2)*np.array([.985,1,1.01]); shade=np.clip(shade,0,255)
    if sm: d=grow(lm>.3)&(lm<.05); d[:RL[0]]&=True; o[d&~((I[:,:,0]>150)&(sat>120)&(np.arange(w)[None]<141))]=(o[d&~((I[:,:,0]>150)&(sat>120)&(np.arange(w)[None]<141))]*.35).astype('u1')
    o=(o*(1-lm[:,:,None])+shade*lm[:,:,None]).astype('u1')
    if not sm:
        z=a[158:182,248:308]; q=z.reshape(-1,3); q=q[q.max(1)>150]; c=np.percentile(q,75,axis=0); o[158:182,248:308]=0; s='흉조편' if c[0]>c[2] else '붕괴편'; _,W=mask(s,M,16,8,8,0,4); tm,_=mask(s,M,16,w,h,302-W,170); tm=np.clip(tm*1.3,0,1); o=np.maximum(o,(tm[:,:,None]*c)).astype('u1')
    return o
def make(D,f):
    b=D.file('SP/'+f); a=dec(f,b); n=text(f,a) if f in T else title(f,a); e=enc(f,b,n,a); assert len(e)==len(b); return e,a,dec(f,e)
FILES=list(T)+['T_WIN.32B','CD_B_IN.32B','CD_A_IN.32B']
if __name__=='__main__':
    os.makedirs('미리보기',exist_ok=True); ims=[]
    for k in 'AB':
        D=sd.Disc(k); os.makedirs('work/new/'+k,exist_ok=True); c=0
        for f in FILES:
            if 'SP/'+f in D.F: e,a,n=make(D,f); open(f'work/new/{k}/SP_{f}','wb').write(e); c+=1; ims+=[(a,n)] if '_WIN' in f or 'CD_' in f else []
        print(k,c)
    o=Image.new('RGB',(1290,560*len(ims))); 
    for i,(a,n) in enumerate(ims): o.paste(Image.fromarray(a).resize((640,368),0),(0,i*375)); o.paste(Image.fromarray(n).resize((640,368),0),(650,i*375))
    o.crop((0,0,1290,375*len(ims))).save('미리보기/제목그림.png')
