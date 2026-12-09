from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import os
W,H=1920,1080
im=Image.open('/home/claude/attal/img/euros1.jpg').convert('RGB')
im=ImageEnhance.Brightness(im).enhance(0.6)
grad=Image.linear_gradient('L').rotate(90).resize((W,H))
dark=Image.new('RGB',(W,H),'#0b1020'); im=Image.composite(im,dark,grad.point(lambda v:min(255,int(v*1.6))))
P='/home/claude/hf/attal/assets/img/p_attal_thumb.png'
if os.path.exists(P):
    p=Image.open(P).convert('RGBA'); r=900/p.height; p=p.resize((int(p.width*r),900)); im.paste(p,(W-p.width-40,H-p.height),p)
d=ImageDraw.Draw(im)
F=lambda s: ImageFont.truetype('/home/claude/hf/attal/assets/Inter-Black.otf',s)
def box(txt,xy,size,fg,bgc,pad=28):
    f=F(size); l,t,r,b=d.textbbox((0,0),txt,font=f); x,y=xy
    d.rounded_rectangle((x,y,x+r-l+2*pad,y+b-t+2*pad),radius=24,fill=bgc); d.text((x+pad-l,y+pad-t),txt,font=f,fill=fg)
    return y+b-t+2*pad
y=box('ET SI…',(70,80),90,'#111','#ffd23f')
y=box('ATTAL',(70,y+30),150,'#ffffff','#6d3fd1',18)
y=box('GAGNAIT 2027 ?',(70,y+20),110,'#111','#ffffff')
y=box('JUSQU’À 270 € DE PLUS, QUI PAIE ?',(70,y+30),72,'#111','#ffd23f')
im.resize((1280,720),Image.LANCZOS).save('miniature-attal-2027.jpg',quality=90)
