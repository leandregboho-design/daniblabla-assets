from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W,H=1920,1080
im=Image.open('/home/claude/philippe/img/retraite.jpg').convert('RGB')
r=max(W/im.width,H/im.height); im=im.resize((int(im.width*r),int(im.height*r)))
im=im.crop(((im.width-W)//2,(im.height-H)//2,(im.width-W)//2+W,(im.height-H)//2+H))
im=ImageEnhance.Brightness(im).enhance(0.6)
grad=Image.linear_gradient('L').rotate(90).resize((W,H))
dark=Image.new('RGB',(W,H),'#0b1020'); im=Image.composite(im,dark,grad.point(lambda v:min(255,int(v*1.6))))
d=ImageDraw.Draw(im)
F=lambda s: ImageFont.truetype('/home/claude/hf/lepen/assets/Inter-Black.otf',s)
def box(txt,xy,size,fg,bgc,pad=28):
    f=F(size); l,t,r,b=d.textbbox((0,0),txt,font=f); x,y=xy
    d.rounded_rectangle((x,y,x+r-l+2*pad,y+b-t+2*pad),radius=24,fill=bgc); d.text((x+pad-l,y+pad-t),txt,font=f,fill=fg)
    return y+b-t+2*pad
y=box('ET SI…',(70,80),90,'#111','#ffd23f')
y=box('PHILIPPE',(70,y+30),130,'#ffffff','#1f4fa8',18)
y=box('GAGNAIT 2027 ?',(70,y+20),110,'#111','#ffffff')
y=box('RETRAITE À 65 ANS, TU SIGNES ?',(70,y+30),72,'#111','#ffd23f')
im.resize((1280,720),Image.LANCZOS).save('miniature-philippe-2027.jpg',quality=90)
