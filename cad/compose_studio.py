"""Compose labels over generated CAD studio renders, not a fabricated photo."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys
from build import parts,MEDIA
src=Path(sys.argv[1])
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f=lambda n,b=False:ImageFont.truetype(bold if b else font,n)
bg=(244,247,248);ink=(20,47,64);teal=(14,110,115);muted=(70,99,115)
for name,title,sub in [('home','Desktop robotic motion demonstrator','Home pose · Three controlled axes · CAD-rendered geometry'),('exploded','Exploded mechanical assembly','Base stack, shoulder yoke and two link forks. Fasteners and cables omitted.')]:
    img=Image.open(src/f'{name}.png').convert('RGB')
    # Keep accurate rendered model; add title and caption around it.
    out=Image.new('RGB',(img.width,img.height+145),bg);out.paste(img,(0,112));d=ImageDraw.Draw(out)
    d.text((35,17),'BMET / ROBOTIC REHABILITATION ARM',font=f(18,True),fill=teal)
    d.text((35,46),title,font=f(30,True),fill=ink)
    d.text((35,85),sub,font=f(17),fill=muted)
    d.text((35,img.height+119),'Educational tabletop model • No human contact or payload',font=f(16),fill=muted)
    out.save(MEDIA/('assembly_home.jpg' if name=='home' else 'exploded_assembly.jpg'),quality=91,optimize=True)
w=1600;cw=400;ch=330;h=4*ch+105
out=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(out)
d.text((36,15),'15 unique custom parts',font=f(40,True),fill=ink)
d.text((36,65),'Rendered from exported solids. Individually scaled; P15 is the fit-test coupon.',font=f(21),fill=muted)
for i,key in enumerate(parts):
    col=i%4;row=i//4;x=col*cw;y=105+row*ch
    im=Image.open(src/f'part_{i:02d}.png').convert('RGB')
    out.paste(im,(x,y+28));d.text((x+15,y+4),key.replace('_',' '),font=f(18,True),fill=ink)
out.save(MEDIA/'part_gallery.jpg',quality=91,optimize=True)
