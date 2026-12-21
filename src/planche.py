from PIL import Image,ImageDraw,ImageFilter,ImageFont
from pathlib import Path
p=Path(__file__).parent
ims=[]
for l in [0,1]:
    a=Image.open(p/('plan%d.png'%l)).convert('RGBA')
    bb=a.getchannel('A').point(lambda x:255 if x>16 else 0).getbbox()
    print(l,bb)
    a=a.crop(bb)
    ims.append(a)
W,H=2800,1640
page=Image.new('RGB',(W,H),'#f5f4ee')
d=ImageDraw.Draw(page)
ink='#203e35';muted='#52665c';subtle='#c7cfc2';terracotta='#a3492b'
def txt(x,y,t,size,serif=False,ink=ink,anchor='lm',bold=False):
    f=ImageFont.truetype('C:/Windows/Fonts/'+('georgia' if serif else 'segoeui')+('b' if bold else '')+'.ttf',size)
    d.text((x,y),t,font=f,anchor=anchor,fill=ink)
txt(103,93,'Ma maison',76,True)
txt(W-100,94,'Maquette 3D des deux niveaux   ·   Dimensions estimées',32,False,muted,'rm')
d.line((100,168,W-100,168),fill=subtle,width=2)
d.line((1250,210,1250,1556),fill=subtle,width=2)
for i,(im,cx) in enumerate(zip(ims,[654,1975])):
    s=min((1070 if i==0 else 1322)/im.width,1178/im.height)
    im=im.resize((round(im.width*s),round(im.height*s)),Image.Resampling.LANCZOS)
    x,y=int(cx-im.width/2),int(800-im.height/2)
    mask=Image.new('L',page.size)
    mask.paste(im.getchannel('A'),(x+2,y+22))
    mask=mask.filter(ImageFilter.GaussianBlur(radius=25)).point(lambda c:c*.2)
    page.paste('#353025',mask=mask)
    page.paste(im,(x,y),im)
    txt(cx,1465,['Rez-de-chaussée','Étage'][i],59,True,anchor='mm')
    txt(cx,1535,['Entrée, escalier et buanderie','Palier, cuisine, séjour, salle d’eau et WC'][i],32,ink=muted,anchor='mm')
page.save(p.parent/'Apercu.jpg',quality=95,subsampling=0)
page.resize((1440,843),Image.Resampling.LANCZOS).save(p/'apercu.jpg',quality=92)
