from PIL import Image,ImageDraw,ImageFont
import numpy as np
F='C:/claude/utils/font/'
L=[F+'eastseadokdo/EastSeaDokdo-Regular.ttf',F+'yeonsung/YeonSung-Regular.ttf',F+'nanumbrushscript/NanumBrushScript-Regular.ttf',F+'songmyung/SongMyung-Regular.ttf','C:/Windows/Fonts/batang.ttc',F+'himelody/HiMelody-Regular.ttf']
o=Image.new('L',(900,1000)); d=ImageDraw.Draw(o); import os,glob
L=[l if os.path.exists(l) else glob.glob(os.path.dirname(l)+'/*.ttf')[0] for l in L]
for i,f in enumerate(L): d.text((10,i*160+5),'월화무환담 흉조편',font=ImageFont.truetype(f,110,index=2 if f.endswith('ttc') else 0),fill=255)
o.save('work/logo_fonts.png')
