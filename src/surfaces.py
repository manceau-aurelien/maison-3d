import numpy as np
from PIL import Image,ImageDraw
from pathlib import Path
import math
P=Path(__file__).parent
N=768
rng=np.random.default_rng(952312)
yy,xx=np.mgrid[0:N,0:N]/N
def rgb(rgb):
    return np.array([int(rgb[i:i+2],16) for i in [0,2,4]])
def noise(x,y=None):
    if y is None:y=x
    a=rng.standard_normal((y,x)).astype('float32')
    return np.array(Image.fromarray(np.tile(a,(3,3))).resize((3*N,3*N),Image.Resampling.BICUBIC))[N:2*N,N:2*N]
def save(name,m):
    im=Image.fromarray(np.clip(m,0,255).astype('uint8'))
    im.save(P/(name+'.jpg'),quality=94,subsampling=0)
def tone(col,off):
    return rgb(col)+off[:,:,None]
def base(col='e8e4de'):
    return tone(col,noise(6)*2+noise(60)*1.5+noise(280)*1+noise(768)*2)
# Vieux chêne
def wood(name,col,amount):
    y=yy+.006*noise(4,4)+.003*noise(6,22)
    z=noise(3,18)
    grain=2*np.sin(y*(2*np.pi*90)+1.4*noise(6,12))+noise(8,160)*3+noise(3,56)*4+noise(12,390)*2+noise(9)*2+z*4
    save(name,tone(col,grain*amount))
wood('chene','ab6440',1.25)
wood('noyer','613627',.94)
wood('miel','bc8452',1.18)
# Fin moucheté
for name,col in [('pierre','e0d8c8'),('mosaique','d6bb90')]:
    a=base(col)
    a+=((noise(340)*13+noise(640)*11+noise(178)*8)*(1 if name=='mosaique' else .58))[:,:,None]
    im=Image.fromarray(np.uint8(np.clip(a,0,255)))
    d=ImageDraw.Draw(im,'RGBA')
    for i in range(19000 if name=='mosaique' else 8000):
        x,y=rng.uniform(0,N,2)
        r=rng.uniform(.25,2.4)
        d.ellipse((x,y,x+r,y+r*1.6),fill=[(57,44,32,115),(234,211,178,111),(255,253,235,154),(91,78,62,107)][i%4])
    im.save(P/(name+'.jpg'),quality=94)
def tile(name,col,n,edge,grout,rotation=False):
    a=base(col)
    if rotation: u,v=(xx+yy)*n,(xx-yy)*n
    else:u,v=xx*n,yy*n
    a+=rng.standard_normal((n,n))[np.floor(u).astype(int)%n,np.floor(v).astype(int)%n,None]*4
    dist=np.minimum(abs(u-np.round(u)),abs(v-np.round(v)))
    g=np.clip(1-dist/edge,0,1)**.7
    a=a*(1-g[:,:,None])+rgb(grout)*g[:,:,None]
    if rotation:
        a-=13*np.exp(-dist/.11)[:,:,None]
        # Losanges sépia du séjour
        r=np.sqrt((u-np.round(u))**2+(v-np.round(v))**2)
        a[r<.075]*=.85
    save(name,a)
tile('gres','af5d40',12,.036,'eed0a6')
tile('tomette','b85835',7,.047,'692827',True)
tile('ardoise','a2a3a0',4,.012,'646969')
tile('ivoire','f6f3eb',7,.026,'a7a399')
save('papier',tone('e9d8c7',noise(7)*3+noise(33)*2.8+noise(88)*2.1+noise(256)*1.8))
# Imprimés de la banquette et des nappes
for name,col,palette,k in [
 ('coton','e2d9cb',['8c7064','aa6845','59706a','ddab59','8e9080'],4),
 ('tissu','d4b68f',['9f5150','b27954','647158','d39068','788356'],5),
 ('nappe','ece4d5',['a34343','c27141','6c856a','949362','695441'],5)]:
    a=base(col)
    if name=='coton':
        e=np.maximum(abs(xx*5%1-.5),abs(yy*5%1-.5))
        a[e>.46]-=25
        a[(e>.37)&(e<.39)]-=12
        a[e<.34]+=6
    im=Image.fromarray(np.uint8(np.clip(a,0,255)))
    d=ImageDraw.Draw(im,'RGBA')
    def leaf(x,y,t,l,w,c):
        d.polygon([(x+l*math.cos(s)*math.cos(t)-w*math.sin(s)*math.sin(t),y+l*math.cos(s)*math.sin(t)+w*math.sin(s)*math.cos(t)) for s in np.linspace(0,6.28,12)], fill=c)
    for i in range(k):
        for j in range(k):
            x=(i+.5)*N/k
            y=(j+.5)*N/k
            sc={'coton':.49,'tissu':1.32,'nappe':1.13}[name]
            if name!='coton':
                x+=rng.uniform(-20,20)
                y+=rng.uniform(-20,20)
            t=rng.random()*6.28
            for b in (-1,1):
                u=t+b*.52
                leaf(x+sc*32*math.cos(u),y+sc*32*math.sin(u),u,22*sc,6*sc,tuple(rgb(palette[2 if b==1 else 3]))+(218,))
            for r in range(6):
                u=t+r*math.pi/3
                leaf(x+sc*13*math.cos(u),y+sc*13*math.sin(u),u,12*sc,5*sc,tuple(rgb(palette[(i+j)%2]))+(199,))
            d.ellipse((x-5*sc,y-5*sc,x+5*sc,y+5*sc),fill=tuple(rgb(palette[4])))
    im.save(P/(name+'.jpg'),quality=94)
