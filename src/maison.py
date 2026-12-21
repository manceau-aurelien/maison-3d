import bpy,bmesh,sys,os,math,random,itertools
from collections import defaultdict
from contextlib import contextmanager
from math import sin,cos,pi,radians,sqrt,atan2
from mathutils import Vector,Matrix
from pathlib import Path
PATH=Path(__file__).resolve().parent
OUT=PATH.parent
random.seed(26)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Maison • intérieur'
sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES'
sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Lumière du jour')
sc.world.use_nodes=True
world=sc.world.node_tree.nodes.get('Background')
world.inputs[0].default_value=(.85,.90,1,1)
world.inputs[1].default_value=.85
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.63
def linear(h):
    return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4]]
mats={}
def mat(name,h,tex='',sz=1,rough=.65,metal=0,alpha=1,emit=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    c=linear(h)+[alpha]
    m.diffuse_color=c
    no=m.node_tree.nodes
    bs=no.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=c
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Alpha'].default_value=alpha
    if emit:
        bs.inputs['Emission Color'].default_value=c
        bs.inputs['Emission Strength'].default_value=emit
    if tex:
        it=no.new('ShaderNodeTexImage')
        it.image=bpy.data.images.load(str(PATH/(tex+'.jpg')),check_existing=True)
        it.location=(-420,320)
        m.node_tree.links.new(it.outputs[0],bs.inputs['Base Color'])
    if alpha<1:
        m.surface_render_method='BLENDED'
    mats[name]=(m,sz)
for k,v in dict(platre='f6f2ea',laque='fffdf6',blanc='f0eee6',plinthe='dfdbcf',craie='edece3',coquille='e6d3bc',caramel='945433',merisier='804126',palissandre='502919',ebene='39242a',sable='dec391',ficelle='b5987b',maille='c6b095',olive='788350',eau='83cac2',paon='146e75',vert='306753',sauge='9ca79c',anis='b0ba7c',pin='3c534d',ciel='7fabb9',orage='567288',nuit='22354b',rouge='b93b37',tomate='d9623b',brique='c45d3e',prune='723044',bordeaux='882c3e',rose='d18b80',citron='e5b443',brun='69332a',cuir='9c422b',couture='c06245',fauteuil='833824',daim='be7852',noir='232327',ecran='182432',anthracite='42434a',acier='515d65',cadre='d9d4c7',lin='ede4d3',ombre='a09684',paille='cca366',bleu='274d68',grille='233f3f',bain='c5d6d3',base='60574e',dalle='9d9180').items():
    mat(k,v,rough=.39 if k in ['merisier','cuir','palissandre','ecran','laque','fauteuil'] else .69)
for name,h,size,rough in [('chene','ab6440',1.21,.43),('miel','bc8452',1.14,.47),('noyer','613627',1.37,.38),('pierre','e0d8c8',.93,.48),('mosaique','d6bb90',.68,.54),('gres','af5d40',.636,.41),('tomette','b85835',1.52,.47),('ardoise','a2a3a0',1.2,.52),('ivoire','f6f3eb',.84,.34),('papier','e9d8c7',1.70,.73),('coton','e2d9cb',1.24,.77),('tissu','d4b68f',.70,.85),('nappe','ece4d5',.84,.74)]:
    mat(name,h,name,size,rough)
mat('bronze','b98a4f',rough=.27,metal=.72)
mat('inox','a6b0b3',rough=.24,metal=.66)
mat('miroir','c8dddd',rough=.075,metal=.82)
mat('verre','a5d7e1',rough=.2,alpha=.19)
mat('depoli','c4d9d9',alpha=.47)
mat('ampoule','ffdf9a',emit=2.2)
mat('voile','fdf7eb',alpha=.64)
mat('ceramique','fdfbf4',rough=.21)
mat('bouteille','285748',rough=.2)
LEVEL=0
H0=2.21
Z1=2.41
H1=2.49
ang=0
xo=yo=zo=0
def level(i):
    global LEVEL,zo,H
    LEVEL=i
    zo=Z1*i
    H=H1 if i else H0
level(0)
@contextmanager
def at(x=0,y=0,z=0,a=0):
    global xo,yo,zo,ang
    saved=xo,yo,zo,ang
    xo,yo,zo=p(x,y,z)
    ang+=radians(a)
    yield
    xo,yo,zo,ang=saved
def p(x,y,z):
    return (xo+x*cos(ang)-y*sin(ang),yo+x*sin(ang)+y*cos(ang),zo+z)
coll={}
for i,title in enumerate(['00  Rez-de-chaussée','01  Étage']):
    cc=coll[i]=bpy.data.collections.new(title)
    sc.collection.children.link(cc)
    for k,n in [('A','Murs et ouvertures'),('S','Escalier'),('P','Sols'),('M','Mobilier'),('L','Suspensions')]:
        coll[i,k]=bpy.data.collections.new(str(i)+' • '+n)
        cc.children.link(coll[i,k])
rig=bpy.data.collections.new('Lumière et points de vue')
sc.collection.children.link(rig)
parts={}
class Part:
    def __init__(self):
        self.v=[]; self.f=[]; self.keys=[]; self.smooth=[]; self.bevel=defaultdict(list)
    def mesh(self,vs,fs,k,r=0,smooth=0):
        i=len(self.v)
        self.v.extend(p(*v) for v in vs)
        if r>0:self.bevel[r].extend(range(i,i+len(vs)))
        self.f.extend(tuple(i+j for j in f) for f in fs)
        self.keys.extend([k]*len(fs))
        self.smooth.extend([(smooth==True if type(smooth)==bool else j<smooth) for j in range(len(fs))])
def group(k,name):
    global part
    part=parts.setdefault((LEVEL,k,name),Part())
boxes=[]
def box(x,y,z,w,d,h,k='platre',r=0):
    if min(w,d,h)<.00001:return
    if 'caps' in args:
        boxes.append((LEVEL,part,(*p(x,y,z),ang,w,d,h,k)))
    vs=[(x+u*w*.5,y+v*d*.5,z+t*h) for t in (0,1) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    fs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    part.mesh(vs,fs,k,min(r,min(w,d,h)*.47))
def rect(x0,x1,y0,y1,z,h,k='platre',r=0):
    box((x0+x1)/2,(y0+y1)/2,z,x1-x0,y1-y0,h,k,r)
def slab(points,z,h,k):
    n=len(points)
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))<0:points=points[::-1]
    vs=[(x,y,zz) for zz in [z,z+h] for x,y in points]
    fs=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    part.mesh(vs,fs,k)
def rod(a,b,r,k='inox',r2=None,n=12):
    if r2 is None:r2=r
    a,b=Vector(a),Vector(b)
    axis=(b-a).normalized()
    if axis.length<.01:return
    right=Vector((1,0,0)) if abs(axis.z)>.999 else Vector((0,0,1)).cross(axis).normalized()
    up=axis.cross(right)
    vs=[pt+rad*(cos(2*pi*i/n)*right+sin(2*pi*i/n)*up) for pt,rad in [(a,r),(b,max(.0002,r2))] for i in range(n)]
    fs=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    part.mesh(vs,fs,k,smooth=n)
def cyl(x,y,z,r,h,k='inox',r2=None,n=24):
    rod((x,y,z),(x,y,z+h),r,k,r2,n)
def pipe(points,r,k='inox',n=10):
    for a,b in zip(points,points[1:]): rod(a,b,r,k,n=n)
def oval(x,y,z,rx,ry,rz,k,n=12,rings=8):
    vs=[(x,y,z-rz)]
    for j in range(1,rings):
        t=j*pi/rings
        vs.extend((x+rx*cos(i*2*pi/n)*sin(t),y+ry*sin(i*2*pi/n)*sin(t),z-rz*cos(t)) for i in range(n))
    vs.append((x,y,z+rz))
    fs=[(0,1+(i+1)%n,i+1) for i in range(n)]
    for j in range(0,rings-2):
        a=1+j*n
        fs.extend((a+i,a+(i+1)%n,a+n+(i+1)%n,a+n+i) for i in range(n))
    a=1+(rings-2)*n
    fs.extend((a+i,a+(i+1)%n,len(vs)-1) for i in range(n))
    part.mesh(vs,fs,k,smooth=True)
def hoop(x,y,z,rx,ry,r,k='inox',n=24):
    pipe([(x+rx*cos(2*pi*i/n),y+ry*sin(2*pi*i/n),z) for i in range(n+1)],r,k,n=6)
def feet(w,d,h,s=.047,k='noyer',z=0,x=0,y=0):
    for a in [-1,1]:
        for b in [-1,1]:
            box(x+a*(w-s)/2,y+b*(d-s)/2,z,s,s,h,k,.003)
def finish():
    print('Construction',len(parts),'objets',flush=True)
    for (l,k,nom),data in parts.items():
        name='RE'[l]+'_'+k+'_'+nom
        if not data.f:continue
        me=bpy.data.meshes.new(name)
        me.from_pydata(data.v,[],data.f)
        mm=list(dict.fromkeys(data.keys))
        for m in mm:me.materials.append(mats[m][0])
        me.polygons.foreach_set('material_index',[mm.index(t) for t in data.keys])
        for f,s in zip(me.polygons,data.smooth):f.use_smooth=s
        if data.bevel:
            bm=bmesh.new()
            bm.from_mesh(me)
            byind=list(bm.verts)
            for radius,indices in data.bevel.items():
                edges=set(e for i in indices for e in byind[i].link_edges)
                out=bmesh.ops.bevel(bm,geom=list(edges),offset=radius,segments=5 if radius>.036 else (3 if radius>=.009 else 1),profile=.5,affect='EDGES',clamp_overlap=True,material=-1)
                if radius>.015:
                    for f in out['faces']:f.smooth=True
            bm.to_mesh(me)
            bm.free()
        me.update()
        uv=me.uv_layers.new(name='Surface').data
        for f in me.polygons:
            n=f.normal
            u,v=(0,1) if abs(n.z)>.65 else ((1,2) if abs(n.x)>abs(n.y) else (0,2))
            scale=mats[mm[f.material_index]][1]
            for j in f.loop_indices:
                a=me.vertices[me.loops[j].vertex_index].co
                uv[j].uv=(a[u]/scale,a[v]/scale)
        ob=bpy.data.objects.new(name,me)
        coll[l,k].objects.link(ob)
        ob['Niveau']=['Rez-de-chaussée','Étage'][l]
        ob['Échelle']='Estimation visuelle'
    print('Maillage terminé',flush=True)
# Cloisons et menuiseries. Les coordonnées des baies sont données sur l'axe du mur.
W=7.12
D=7.72
X=3.55
def wall(name,axis,beg,end,c,th,holes=(),k='platre',trim=True):
    group('A',name)
    with at(0 if axis=='x' else c,c if axis=='x' else 0,0,0 if axis=='x' else 90):
        prev=beg
        for start,width,sill,top in list(holes)+[(end,0,0,H)]:
            if start>prev:
                rect(prev,start,-th/2,th/2,0,H,k)
                if trim:rect(prev,start,-th/2-.012,th/2+.012,.004,.067,'plinthe',.003)
            if sill>.001:
                box(start+width/2,0,0,width,th,sill,k)
                box(start+width/2,0,sill-.022,width+.038,th+.085,.025,'blanc',.003)
                if trim:box(start+width/2,0,.005,width,th+.023,.066,'plinthe')
            if top<H:box(start+width/2,0,top,width,th,H-top,k)
            prev=start+width
def win(name,axis,c,x,w,z,h,panes=1,rail=False,glass='verre',door=False):
    group('A',name)
    with at(x if axis=='x' else c,c if axis=='x' else x,z,0 if axis=='x' else 90):
        for u in [-1,1]:
            box(u*(w/2-.024),0,0,.048,.129,h,'blanc',.004)
        for t in (0,h-.05): box(0,0,t,w,.12,.05,'plinthe',.004)
        b=(w-.08)/panes
        for i in range(panes):
            xx=(i-(panes-1)*.5)*b
            for sign in (-1,1): box(xx+sign*(b/2-.025),0,.05,.05,.086,h-.1,'laque',.003)
            for zz in [.049,h-.102]:box(xx,0,zz,b,.086,.053,'laque',.003)
            box(xx,0,.102,b-.09,.009,h-.203,glass)
            if i==0:
                u=xx+b*.5-.036
                t=1.02 if door else h*.45
                for m in (-1,1):
                    rod((u,.035*m,t),(u,.089*m,t),.013)
                    rod((u,.089*m,t),(u-(.105 if door else 0),.089*m,t if door else t-.1),.012)
        if rail:
            # Ferronnerie en croisillons
            for slope in (1.36,-1.36):
                for i in range(-2,10):
                    a=i*.44
                    points=[]
                    for u in [-w*.5+.054,w*.5-.054]:
                        if .05<a+slope*u<h-.05:points.append((u,-.063,a+slope*u))
                    for t in [.05,h-.05]:
                        u=(t-a)/slope
                        if abs(u)<=w*.5-.054:points.append((u,-.063,t))
                    if len(points)==2:rod(*points,.009,'grille',n=6)
            for u in (-1,1):
                box(u*(w/2-.026),-.067,0,.052,.036,h,'grille',.005)
            for zz in (0,h-.042):box(0,-.067,zz,w,.037,.042,'grille')
def door(name,axis,c,start,w,hinge,angle,typ='plain',hh=2.06,th=.105):
    group('A',name)
    wood=typ in ['french','six']
    k='chene' if wood else 'blanc'
    with at(start if axis=='x' else c,c if axis=='x' else start,0,0 if axis=='x' else 90):
        for xx in (0,w):box(xx,0,.002,.058,th+.035,hh,k,.004)
        box(w/2,0,hh-.025,w+.056,th+.04,.057,k,.004)
        box(w/2,0,.001,w-.04,th,.01,'inox',.002)
        sgn=1 if hinge==0 else -1
        b=w-.065
        with at(.032 if hinge==0 else w-.032,0,.016,angle):
            with at(sgn*b/2,0):
                h=hh-.071
                if typ=='plain':
                    box(0,0,0,b,.041,h,k,.005)
                else:
                    foot=.44 if typ!='six' else .73
                    side=.087 if typ!='frost' else .178
                    for xx in (-1,1):
                        box(xx*(b-side)/2,0,0,side,.041,h,k,.004)
                    bw=b-2*side
                    box(0,0,0,bw,.041,foot,k,.003)
                    box(0,0,h-.118,bw,.042,.118,k,.003)
                    if wood:
                        for f in [-1,1]:
                            box(0,f*.022,.06,bw-.058,.022,foot-.118,'merisier',.006)
                            box(0,f*.032,.083,bw-.111,.008,foot-.159,'chene',.002)
                        rows=4 if typ=='french' else 3
                        for j in range(1,rows):box(0,0,foot+j*(h-.118-foot)/rows,bw,.036,.034,k,.003)
                        box(0,0,foot,.032,.039,h-.118-foot,k,.003)
                    box(0,0,foot,bw,.009,h-.118-foot,'depoli' if typ=='frost' else 'verre')
                for side in (-1,1):
                    x=sgn*(b/2-.051)
                    metal='bronze' if wood else 'inox'
                    box(x,side*.025,.925,.039,.013,.184,metal,.006)
                    rod((x,.026*side,1.04),(x,.074*side,1.04),.014,metal)
                    rod((x,.074*side,1.04),(x-sgn*.095,.074*side,1.04),.013,metal)
def floor(name,x0,x1,y0,y1,k):
    group('P',name)
    rect(x0,x1,y0,y1,-.20,.168,'dalle')
    rect(x0,x1,y0,y1,-.032,.032,k)
    rect(x0+.014,x1-.014,y0+.014,y1-.014,-.215,.018,'base')
# Rez-de-chaussée, seulement les espaces visités.
floor('Entrée',1.18,3.83,-.18,3.51,'gres')
floor('Pied de l’escalier',-.16,3.83,3.51,4.50,'gres')
floor('Sous la volée',-.16,.64,4.5,5.51,'ardoise')
floor('Buanderie',.64,3.83,4.50,D+.18,'ardoise')
wall('Façade de l’entrée','x',1.18,3.83,-.09,.18,[(1.32,.76,1.43,2.1),(2.59,.94,0,2.14)])
win('Châssis à losanges','x',-.08,1.70,.76,1.43,.67,1,True,'depoli')
win('Porte à losanges','x',-.08,3.06,.94,0,2.14,1,True,'depoli',True)
wall('Entrée • côté console','y',0,3.5,1.25,.14,[(1.77,.84,0,2.06)])
door('Porte fermée de l’entrée','y',1.25,1.77,.84,1,0,th=.14)
wall('Entrée • côté banquette','y',0,4.5,3.76,.14)
wall('Accès à la buanderie','x',1.05,3.70,4.50,.10,[(2.4,.78,0,2.06)])
door('Porte de la buanderie','x',4.5,2.4,.78,0,87)
wall('Buanderie • passage vitré','y',4.5,D,3.76,.14,[(4.73,.90,0,2.05)])
door('Boiserie à six carreaux','y',3.76,4.73,.90,0,4,'six',2.05,.14)
wall('Buanderie • jardin','x',.64,3.83,D+.09,.18,[(1.14,.73,1.03,1.99),(2.01,.92,0,2.07)])
win('Fenêtre de la buanderie','x',D+.08,1.505,.73,1.03,.96)
win('Sortie de la buanderie','x',D+.08,2.47,.92,0,2.07,door=True)
wall('Buanderie • évier','y',5.49,D,.71,.14)
wall('Escalier • retour','x',-.16,1.29,3.50,.12)
wall('Escalier • extérieur','y',3.56,5.53,-.08,.16)
wall('Escalier • sous-face','x',0,1.14,5.5,.12)
group('A','Escalier • niche')
box(1.09,5.005,0,.1,.91,1.545,'platre')
box(1.62,5.494,1.545,.98,.109,.666,'platre')
box(.042,4.50,0,.085,1.882,2.41,'platre')
box(1.037,4.50,0,.07,.104,2.21,'platre')
# Marches balancées, deux volées, jour central
def stairs(up=False):
    group('S','Départ vers le niveau supérieur' if up else 'Escalier tournant')
    xc=1.024
    yc=4.5
    def step(poly,z,dh):
        bottom=0 if not up and z<=1.17 else max(0,z-dh-.077)
        slab(poly,bottom,z-bottom-.03,'craie')
        slab(poly,z-.03,.03,'pierre')
        a,b=poly[0],poly[1]
        rod((*a,z-.014),(*b,z-.014),.018,'pierre',n=10)
    r=.94; inside=.052
    xend=2.18 if not up else 2.11
    dh=Z1/15 if not up else .18
    for i in range(4):
        x1=xend+(xc-xend)*i/4
        x2=xend+(xc-xend)*(i+1)/4
        step([(x1,yc-r),(x1,yc-inside),(x2,yc-inside),(x2,yc-r)],(i+1)*dh,dh)
    def turn(t,rad):
        return (xc-rad*sin(t),yc-rad*cos(t))
    def out(t):return turn(t,r/max(abs(sin(t)),abs(cos(t))))
    for i in range(6 if not up else 3):
        a,b=i*pi/6,(i+1)*pi/6
        poly=[out(a),turn(a,inside),turn(b,inside),out(b)]
        if i in (1,4):poly.append(out((a+b)*.5))
        step(poly,(5+i)*dh,dh)
    if not up:
        for i in range(4):
            x1=xc+(2.11-xc)*i/4
            x2=xc+(2.11-xc)*(i+1)/4
            step([(x1,yc+inside),(x1,yc+r),(x2,yc+r),(x2,yc+inside)],(11+i)*dh,dh)
    rail=[(xend-.09,3.63,.93),(1.05,3.63,dh*4+.87),(.17,3.63,dh*5.6+.87),(.17,4.50,dh*7+.87)]
    if not up:
        rail[0]=(1.239,3.63,dh*3.35+.87)
        rail+=[(.17,5.37,dh*8.6+.87),(1.03,5.37,dh*10+.87),(2.02,5.37,dh*14+.86)]
    pipe(rail,.019,'inox')
    for xx,yy,z in rail:
        rod((xx,yy,z),(.078 if yy==4.50 else xx,3.56 if yy<4 else 5.445 if yy>5 else yy,z-.094),.009,'inox')
stairs()
# Étage habité
level(1)
floor('Cuisine',-.18,X,-.18,3.50,'mosaique')
floor('Dégagement',2.11,X,3.50,5.50,'mosaique')
floor('Palier',2.11,X,5.50,6.73,'mosaique')
floor('Salle d’eau',-.18,2.11,5.50,D+.18,'ardoise')
floor('WC',2.11,X,6.73,D+.18,'lin')
floor('Séjour traversant',X,W+.18,-.18,D+.18,'tomette')
floor('Balcon',3.72,7.15,-1.06,-.18,'pierre')
group('A','Garde-corps du balcon')
for x in [3.77,4.88,5.98,7.10]:
    box(x,-1,0,.042,.042,1.025,'blanc',.004)
for z in [.09,.93,1.02]:
    box(5.435,-1,z,3.38,.05,.035,'blanc',.006)
    for x in [3.77,7.10]:box(x,-.58,z,.04,.84,.035,'blanc',.004)
for i in range(31):
    x=3.78+i*.1105
    jog=.033 if i%2 else -.033
    pipe([(x,-1,.1),(x+jog,-1,.50),(x,-1,.94)],.009,'blanc',n=6)
for x in [3.77,7.10]:
    for j in range(7):box(x,-.91+j*.107,.09,.019,.019,.85,'blanc')
wall('Cuisine • rue','x',-.18,X,-.09,.18,[(.86,1.67,.88,2.31)])
win('Fenêtre de la cuisine','x',-.09,1.695,1.67,.88,1.43,2)
wall('Séjour • balcon','x',X,W+.18,-.09,.18,[(4.60,1.54,0,2.34)],'papier')
win('Porte-fenêtre du balcon','x',-.09,5.37,1.54,0,2.34,2,door=True)
wall('Séjour • jardin','x',X,W+.18,D+.09,.18,[(4.53,1.58,0,2.34)],'papier')
win('Porte-fenêtre du salon','x',D+.09,5.32,1.58,0,2.34,2,glass='depoli',door=True)
wall('Séjour • buffet','y',0,D,W+.09,.18,k='papier')
wall('Séjour • portes','y',0,D,X,.10,[(3.66,.86,0,2.10),(4.79,.85,0,2.10)],'platre')
door('Entrée du séjour','y',X,3.66,.86,1,84,'frost',2.10)
door('Seconde porte du séjour','y',X,4.79,.85,0,0,'frost',2.10)
group('A','Papier peint • séjour')
for y0,y1 in [(0,3.62),(4.56,4.75),(5.68,D)]:
    box(X+.052,(y0+y1)/2,.074,.005,y1-y0,H-.075,'papier')
wall('Cuisine • placards','y',0,3.50,-.09,.18)
wall('Cuisine • palier','x',0,3.50,3.50,.12,[(2.43,.93,0,2.10)])
door('Porte de la cuisine','x',3.5,2.43,.93,1,92,'plain',2.1,.12)
wall('Trémie • mur latéral','y',3.50,5.50,-.09,.18)
wall('Trémie • noyau','x',1.02,2.11,4.5,.1,trim=False)
group('A','Trémie • bordure')
box(.042,4.5,0,.085,1.881,H1,'platre')
box(1.055,5.50,-.20,2.11,.12,.20,'platre')
box(1.055,3.50,-.20,2.11,.12,.20,'platre')
box(1.567,4.50,-.20,1.086,.1,.20,'platre')
wall('Trémie • palier','y',4.45,5.50,2.11,.1,[(4.54,.9,0,2.1)],trim=False)
door('Porte vitrée sur l’escalier','y',2.11,4.54,.90,1,52,'french',2.10)
wall('Salle d’eau • cloison','x',0,2.11,5.50,.12)
wall('Salle d’eau • retour','y',5.50,D,2.11,.10,[(5.73,.83,0,2.07)])
door('Porte de la salle d’eau','y',2.11,5.73,.83,0,89,'plain',2.07)
wall('Salle d’eau • vasque','y',5.5,D,-.09,.18)
wall('Sanitaires • jardin','x',-.18,X,D+.09,.18,[(1.19,.76,1.07,2.14),(2.23,.66,1.03,2.14)])
win('Fenêtre de douche','x',D+.09,1.57,.76,1.07,1.07,glass='depoli')
win('Fenêtre des WC','x',D+.09,2.56,.66,1.03,1.11,glass='depoli')
wall('WC • palier','x',2.16,3.50,6.73,.10,[(2.70,.76,0,2.07)])
door('Porte des WC','x',6.73,2.70,.76,1,-85,'plain',2.07)
stairs(True)
# Mobilier. L'avant des meubles est orienté vers -Y dans leur repère local.
def cab(x,y,z,w,d,h,n=2,k='chene',knob='bronze',panel=True):
    box(x,y,z,w-.016,d-.042,h-.008,k,.005)
    for i in range(n):
        xx=x+(i-(n-1)/2)*w/n
        f=y-d/2
        box(xx,f,z+.005,w/n-.007,.038,h-.01,k,.006)
        if panel:
            inner='merisier' if k=='chene' else 'palissandre' if k=='noyer' else k
            box(xx,f-.020,z+.045,w/n-.098,.012,h-.09,inner,.005)
            box(xx,f-.03,z+.062,w/n-.128,.011,h-.124,k,.004)
        side=-1 if (i%2==1) else 1
        rod((xx+side*(w/(2*n)-.042),f-.02,z+h*.62),(xx+side*(w/(2*n)-.042),f-.064,z+h*.62),.017,knob,n=10)
def table(x,y,w,d,h,k='chene',cloth=None):
    feet(w-.13,d-.13,h-.064,.067,k,x=x,y=y)
    box(x,y,h-.125,w-.096,d-.096,.083,k,.009)
    box(x,y,h-.056,w,d,.056,k,.016)
    if cloth:
        box(x,y,h-.004,w+.02,d+.02,.014,cloth,.006)
        for t in [-1,1]:
            box(x+t*(w/2+.006),y,h-.197,.01,d+.01,.198,cloth,.003)
            box(x,y+t*(d/2+.006),h-.207,w+.014,.008,.214,cloth,.002)
def chair(x,y,a=0,k='noyer',style=0):
    with at(x,y,0,a):
        feet(.394,.406,.435,.035,k)
        box(0,0,.4,.427,.43,.048,k,.008)
        box(0,-.008,.439,.394,.387,.044,'prune' if style==1 else 'paille',.019)
        for s in (-1,1):
            box(s*.174,-.005,.183,.022,.371,.025,k,.003)
            box(0,.176*s,.216,.375,.022,.025,k,.003)
            rod((s*.18,.175,.44),(s*.18,.219,.989),.021,k,.017)
            cyl(s*.18,.219,.977,.022,.035,k,.012,n=10)
        box(0,.213,.865,.375,.043,.082,k,.014)
        for j in (-1,0,1):
            rod((j*.084,.178,.452),(j*.084,.212,.886),.012,k,n=8)
        if style==1:box(0,.205,.676,.375,.037,.07,k,.01)
def office(x,y,a):
    with at(x,y,0,a):
        cyl(0,0,.084,.044,.39,'acier',n=12)
        for j in range(5):
            with at(a=j*72):
                rod((0,.0,.137),(0,.308,.071),.022,'anthracite',.017,n=7)
                rod((-.026,.303,.042),(.026,.303,.042),.044,'noir')
        box(0,0,.405,.506,.49,.108,'anthracite',.05)
        box(0,0,.48,.484,.485,.057,'noir',.026)
        box(0,.232,.466,.45,.12,.58,'anthracite',.054)
        box(0,.181,.537,.334,.083,.466,'noir',.038)
        box(0,.256,1.138,.399,.126,.174,'anthracite',.057)
        for t in (-1,1):
            rod((t*.194,.225,.935),(t*.106,.25,1.235),.061,'anthracite',.054)
            box(t*.27,.033,.467,.045,.086,.225,'noir',.014)
            box(t*.27,.018,.667,.064,.272,.042,'anthracite',.017)
        box(0,.192,1.21,.113,.005,.012,'maille')
def seat(x,y,w,a,k='cuir',count=2):
    with at(x,y,0,a):
        feet(w-.17,.672,.159,.079,'palissandre')
        box(0,0,.116,w-.036,.792,.252,k,.085)
        box(0,.285,.23,w-.027,.243,.60,k,.104)
        for s in [-1,1]:
            box(s*(w/2-.098),-.006,.265,.205,.806,.35,k,.093)
            if k!='tissu':
                rod((s*(w/2-.098),-.307,.563),(s*(w/2-.098),.255,.604),.102,k,.119,n=18)
            else:box(s*(w/2-.097),0,.587,.19,.76,.045,'miel',.018)
        b=(w-.374)/count
        for i in range(count):
            u=(i-(count-1)/2)*b
            box(u,-.108,.312,b-.01,.626,.148,k,.067)
            box(u,.193,.442,b-.009,.209,.437,k,.085)
            if k!='tissu':
                rod((u-b*.4,-.418,.377),(u+b*.4,-.418,.377),.005,'couture')
        for s in ([-1,1] if count>1 else [1]):
            with at(s*(w/2-.415),-.039,.443,14*s):
                box(0,0,0,.351,.16,.297,'rose' if k=='cuir' and s==1 else 'ficelle' if k=='cuir' else 'paon' if k=='tissu' else 'daim',.074)
def books(x,y,z,w,ht=.24):
    i=x-w/2
    while i<x+w/2-.025:
        b=min(random.uniform(.023,.055),x+w/2-i)
        h=ht*random.uniform(.72,1.08)
        k=random.choice(['lin','bleu','rouge','bordeaux','olive','sable','paon','caramel','daim','paille','papier','nuit'])
        box(i+b*.5,y,z,b-.002,.152,h,k)
        if random.random()>.35:box(i+b*.5,y-.077,z+h*.75,b*.81,.003,.008,'coquille')
        i+=b
def bottle(x,y,z,h,k):
    r=h*.135
    cyl(x,y,z,r,h*.61,k,n=12)
    cyl(x,y,z+h*.61,r,h*.15,k,r*.45,n=12)
    cyl(x,y,z+h*.76,r*.45,h*.24,k,n=12)
    cyl(x,y,z+h*.90,r*.52,h*.115,'bronze' if k=='bouteille' else 'laque',n=12)
    cyl(x,y,z+h*.18,r*1.012,h*.29,'lin',n=12)
def bouquet(x,y,z):
    cyl(x,y,z,.082,.14,'bain',.064)
    cyl(x,y,z+.14,.064,.046,'bain',.044)
    for j in range(11):
        u=j*2.39
        f=random.uniform(.068,.165)
        dx=f*cos(u);dy=f*sin(u);h=.56-f*1.14+random.uniform(-.05,.05)
        rod((x,y,z+.17),(x+dx,y+dy,z+h),.004,'vert',n=5)
        oval(x+dx*.75,y+dy*.75,z+h*.74,.031,.023,.048,'olive',7,4)
        oval(x+dx,y+dy,z+h,.046,.039,.037,['rouge','citron','laque','rose'][j%4],8,5)
def picture(x,y,z,w,h,a=0,style=0):
    with at(x,y,z,a):
        box(0,0,0,w,.033,h,'miel' if style%2 else 'noyer',.005)
        box(0,-.018,.024,w-.04,.012,h-.048,'lin')
        box(0,-.026,h*.123,w*.79,.008,h*.76,['ciel','sable','paon'][style%3])
        oval(w*.115,-.032,h*.62,.089*w,.005,h*.094,'citron',12,6)
        for j in range(3):
            oval(w*(.15-j*.15),-.037-.003*j,h*(.291-j*.052),w*(.20+j*.041),.004,h*(.138-j*.028),['brique','orage','vert','bordeaux'][(style+j)%4],12,6)
def lamp(x,y):
    cyl(x,y,.002,.148,.036,'bronze',.114)
    cyl(x,y,.035,.013,1.49,'bronze')
    cyl(x,y,1.138,.043,.137,'noyer',.019)
    cyl(x,y,1.233,.232,.346,'bordeaux',.159,32)
    cyl(x,y,1.227,.235,.011,'sable',n=32)
    cyl(x,y,1.574,.162,.009,'sable',n=32)
    oval(x,y,1.59,.022,.022,.024,'bronze')
def tap(x,y,z):
    pipe([(x,y,z),(x,y,z+.17),(x,y-.043,z+.211),(x,y-.155,z+.211),(x,y-.166,z+.172)],.014,'inox')
    cyl(x,y,z,.031,.048,'inox')
    rod((x,y,z+.047),(x+.069,y,z+.103),.011)
def basin(x,y,z,w,d,k='ceramique'):
    box(x,y,z-.154,w-.018,d-.02,.11,k,.031)
    for u in [-1,1]:
        box(x+u*(w/2-.024),y,z-.11,.048,d,.133,k,.013)
    box(x,y-d/2+.027,z-.11,w-.056,.054,.133,k,.013)
    box(x,y+d/2-.054,z-.11,w-.056,.108,.133,k,.013)
    cyl(x,y,z-.043,.028,.004,'inox')
def radiator(x,y,w,h):
    box(x,y,.146,w,.07,h,'plinthe',.012)
    for j in range(round(w/.046)):
        box(x-w/2+.022+j*.046,y+.039,.154,.034,.054,h-.014,'blanc',.007)
    for dx in [-w*.5,w*.5]:
        cyl(x+dx,y,.006,.011,.64,'plinthe')
def drapes(y,back):
    f=-1 if back else 1
    rod((4.04,y,2.38),(6.66,y,2.38),.017,'noyer')
    for s in (-1,1):
        oval(5.35+s*1.32,y,2.38,.043,.03,.03,'bronze')
        if (back and s==1) or (not back and s==1):
            n=19 if back else 9
            for j in range(n):
                xx=5.35+s*(.96-j*.039)
                cyl(xx,y+f*(.013+.019*(j%2)),.04,.034,2.31,'voile',.027,n=9)
                cyl(xx,y,2.349,.023,.031,'lin',n=7)
        else:
            for j in range(4):cyl(4.44+j*.043,y+f*.02,.032,.033,2.31,'voile',.027,n=9)
def shelf(x,y,w,d,h,n,k):
    for s in [-1,1]:box(x+s*(w/2-.014),y,.02,.028,d,h-.02,k,.004)
    for j in range(n+1):box(x,y,.038+j*(h-.066)/n,w-.045,d,.028,k,.003)
    box(x,y+d/2-.008,.038,w-.028,.017,h-.05,k)
# Séjour traversant
group('M','Rideaux et tringles du séjour')
drapes(.125,False)
drapes(D-.115,True)
group('M','Bibliothèque et imprimante')
with at(3.79,1.55,0,90):
    shelf(.415,0,.784,.319,1.83,5,'blanc')
    for j in range(5):
        books(.414,-.039,.066+j*.3528,.59 if j%2 else .694,.275)
    shelf(-.377,0,.734,.356,.838,2,'noyer')
    box(-.364,-.01,.102,.537,.29,.298,'ficelle',.009)
    books(-.4,-.03,.453,.54)
    box(-.38,0,.841,.41,.321,.152,'noir',.026)
    box(-.38,0,.993,.403,.315,.019,'acier',.006)
    box(-.38,-.146,.896,.27,.198,.006,'laque')
    for j in range(6):
        box(-.573,0,1.012+j*.017,.17,.22,.016,['ciel','lin','tomate'][j%3])
group('M','Buffet sculpté')
with at(6.854,2.38,0,-90):
    feet(2.40,.42,.201,.068)
    cab(0,0,.169,2.55,.477,.694,4,'noyer')
    box(0,0,.847,2.625,.565,.059,'noyer',.011)
    box(0,.186,.904,2.49,.045,.936,'palissandre')
    for s in [-1,1]:
        cab(s*.887,.044,.943,.732,.333,.795,1,'noyer')
    def carved(cx,cy,z,r):
        for i in range(8):
            c=i*pi/4
            def pos(t,l):return (cx+l*cos(c+t),cy,z+l*sin(c+t))
            # Dessin rayonnant des portes
            q=[pos(0,.016),pos(-.38,r*.81),pos(0,r),pos(.38,r*.81),(cx+r*.62*cos(c),cy-.047,z+r*.62*sin(c))]
            part.mesh(q,[(j,(j+1)%4,4) for j in range(4)],'noyer' if i%2 else 'palissandre')
    for s in [-1,1]:carved(.887*s,-.149,1.34,.296)
    for j in range(4):carved((j-1.5)*.6375,-.285,.52,.233)
    box(0,.029,1.747,2.605,.412,.07,'noyer',.01)
    box(0,.023,1.283,1.076,.329,.037,'noyer',.004)
    books(-.218,.026,1.306,.472,.258)
    books(.206,.015,.911,.462,.232)
    for j in range(4):
        cyl(.288,.038,1.306+j*.027,.098,.023,'ceramique',.114)
    for j in range(3):
        box(-.775+.297*j,.019,1.817,.186,.043,.20,'miel',.004)
        box(-.775+.297*j,-.006,1.835,.144,.012,.16,['orage','lin','paon'][j])
    cyl(.765,0,1.817,.072,.227,'bain',.046)
    for t in [-1,1]:
        pts=[(.25+t*.148+.125*cos(i*pi/10),0,1.953+.125*sin(i*pi/10)) for i in range(21)]
        pipe(pts,.008,'acier',6)
    pipe([(.102,0,1.953),(.21,0,2.133),(.30,0,1.956),(.102,0,1.953),(.35,0,2.096),(.40,0,1.953)],.008,'acier',6)
group('M','Table du séjour')
table(5.31,2.241,1.00,1.98,.766,'noyer','coton')
with at(5.202,2.292,.779,-90):
    box(0,0,0,.371,.247,.021,'acier',.009)
    box(0,.114,.019,.37,.017,.24,'noir',.008)
    box(0,.104,.033,.344,.005,.21,'ecran',.002)
    box(0,.017,.022,.33,.111,.004,'noir')
    for j in range(4):box(0,-.025+j*.028,.026,.32,.003,.001,'acier')
    box(0,-.076,.021,.108,.059,.002,'anthracite')
bottle(5.592,2.826,.777,.254,'bouteille')
cyl(5.54,2.597,.778,.043,.112,'bain')
for j in range(3):box(5.53,1.715,.779+.032*j,.21,.272,.03,['nuit','tomate','lin'][j],.003)
group('M','Chaises du séjour')
office(4.398,2.365,95)
office(6.078,1.894,-70)
chair(6.033,2.998,-97)
chair(5.956,.492,176)
chair(4.218,.36,165)
chair(6.675,.388,-166)
group('M','Échiquier')
box(4.22,.36,.484,.377,.377,.016,'miel')
for i in range(8):
    for j in range(8):
        box(4.22+.043*(i-3.5),.36+.043*(j-3.5),.5,.043,.043,.002,'palissandre' if (i+j)%2 else 'sable')
        if j in [0,1,6,7]:
            co='noyer' if j>4 else 'lin'
            h=.031 if j in (1,6) else .045
            cyl(4.22+.043*(i-3.5),.36+.043*(j-3.5),.503,.014,h,co,.007,8)
group('M','Salon • cuir cognac')
seat(6.662,6.465,1.898,-90,'cuir')
seat(6.40,4.891,.926,-58,'fauteuil',1)
box(4.955,5.699,0,.433,.447,.42,'lin',.042)
group('M','Salon • table basse')
cyl(5.544,6.398,.4,.468,.049,'miel',n=42)
cyl(5.544,6.398,.096,.33,.029,'chene',n=36)
for theta in (0,120,240):
    with at(5.544,6.398,0,theta):cyl(0,.279,.01,.028,.394,'chene',.044)
box(5.409,6.425,.452,.226,.252,.038,'nuit',.003)
box(5.409,6.425,.49,.213,.246,.013,'lin')
cyl(5.761,6.277,.45,.059,.069,'ceramique',.065)
cyl(5.761,6.277,.518,.056,.003,'palissandre')
group('M','Salon • télévision')
with at(3.842,6.676,0,90):
    cab(0,0,.088,1.268,.416,.387,3,'noyer')
    box(0,0,.472,1.295,.47,.04,'noyer',.01)
    box(0,.01,.514,.91,.053,.576,'noir',.018)
    box(0,-.017,.54,.87,.005,.527,'ecran')
    for i in (-1,1):
        box(.336*i,0,.492,.035,.218,.033,'anthracite',.007)
        box(.545*i,0,.512,.118,.145,.257,'anthracite',.008)
        rod((.545*i,-.073,.612),(.545*i,-.083,.612),.04,'noir')
group('M','Salon • lampadaire et guéridon')
lamp(6.869,5.353)
table(6.834,3.994,.483,.503,.631,'noyer')
bouquet(6.82,4.01,.633)
cyl(6.055,5.434,0,.142,.439,'palissandre',.051)
cyl(6.055,5.434,.439,.207,.026,'pin')
group('M','Tableaux du séjour')
for y,w,a in [(4.074,.44,0),(4.789,.337,1),(6.23,.54,2)]:
    picture(W-.023,y,1.37,w,.394,-90,a)
picture(3.62,6.74,1.426,.311,.422,90,1)
picture(6.634,.027,1.396,.38,.338,180,0)
picture(4.018,.027,1.526,.205,.296,180,2)
group('L','Lustre de la salle à manger')
cyl(5.31,2.22,1.916,.021,.558,'bronze')
cyl(5.31,2.22,1.864,.113,.156,'noyer',.064)
for j in range(5):
    with at(5.31,2.22,1.935,72*j):
        pipe([(0,0,0),(0,.174,-.076),(0,.326,-.062),(0,.37,.006)],.021,'bronze')
        cyl(0,.37,-.001,.064,.047,'bronze',.036)
        cyl(0,.37,.046,.026,.122,'lin')
        oval(0,.37,.19,.034,.034,.061,'ampoule')
# Cuisine
group('M','Radiateur de la cuisine')
radiator(1.71,.095,1.14,.694)
group('M','Cuisine • meubles en merisier')
with at(.314,1.72,0,90):
    # Vue de face, de la fenêtre vers le palier
    box(-.04,0,0,3.346,.492,.137,'palissandre')
    cab(-1.068,0,.097,1.145,.555,.739,2)
    cab( .876,0,.097,1.458,.555,.711,3)
    box(-1.074,-.005,.838,1.16,.629,.048,'miel',.009)
    box(.369,-.005,.838,.438,.629,.048,'ceramique',.012)
    box(.885,.286,.863,1.55,.026,1.112,'ivoire')
    box(-.799,.286,.868,1.826,.026,1.112,'ivoire')
    cab(-1.063,.118,1.494,1.14,.334,.776,2)
    cab(.876,.118,1.514,1.454,.334,.756,3)
    cab(-.176,.118,1.805,.643,.334,.47,2)
    box(-.012,.12,2.273,3.322,.365,.035,'palissandre',.005)
    for i in range(3): box(-1.081,-.285,.515+i*.09,.452,.038,.081,'chene',.006)
    # Double évier
    basin(.839,-.01,.863,.501,.583)
    basin(1.339,-.01,.863,.501,.583)
    tap(1.083,.165,.885)
    for j in range(7):
        box(.201+.057*j,0,.887,.011,.44,.009,'plinthe',.002)
    bottle(1.522,.166,.884,.223,'paon')
    # Cuisinière et hotte
    box(-.176,.005,.028,.619,.605,.83,'blanc',.016)
    box(-.176,-.306,.153,.568,.017,.444,'noir',.008)
    box(-.176,-.319,.2,.481,.011,.31,'ecran',.004)
    box(-.176,-.338,.633,.522,.054,.037,'inox',.009)
    for j in range(6):
        x=-.422+.1*j
        rod((x,-.299,.744),(x,-.334,.744),.024,'anthracite')
    box(-.176,0,.863,.612,.58,.019,'noir',.006)
    for i in range(4):
        cyl(-.325+.288*(i%2),-.133+.266*(i//2),.882,.099,.003,'anthracite')
    cyl(-.036,.127,.88,.087,.116,'acier',.104)
    cyl(-.036,.127,.992,.092,.005,'noir')
    rod((-.032,.155,.982),(.163,.19,.982),.014,'noir')
    box(-.176,.011,1.656,.659,.539,.146,'inox',.017)
    box(-.176,-.261,1.727,.64,.018,.062,'anthracite',.005)
    box(-1.184,.054,.887,.556,.381,.321,'lin',.019)
    box(-1.226,-.145,.91,.412,.016,.255,'noir',.005)
    for z in [.978,1.102]:
        rod((-.967,-.135,z),(-.967,-.169,z),.026,'inox')
    for j in range(4):
        bottle(-.825+.077*j,.089,.889,.22+.028*(j%3),['bouteille','citron','bouteille','tomate'][j])
    rod((-.175,-.06,2.293),(-.175,-.105,2.293),.162,'noyer',n=30)
    rod((-.175,-.107,2.293),(-.175,-.11,2.293),.143,'lin',n=30)
    pipe([(-.27,-.118,2.34),(-.175,-.118,2.293),(-.103,-.118,2.398)],.006,'noir')
group('M','Cuisine • buffet et machines')
with at(1.417,3.18):
    cab(0,0,.081,1.51,.448,.76,3)
    box(0,.01,.832,1.532,.5,.055,'noyer',.009)
    box(-.532,.01,.889,.252,.291,.345,'noir',.029)
    box(-.52,-.101,.92,.208,.166,.203,'acier',.013)
    cyl(-.522,-.131,.91,.084,.162,'inox')
    box(-.112,0,.89,.45,.344,.239,'anthracite',.04)
    box(-.112,0,1.094,.455,.348,.052,'noir',.019)
    cyl(.251,.014,.89,.053,.346,'noir')
    box(.251,.004,1.213,.111,.2,.049,'anthracite',.012)
    bottle(.544,-.051,.895,.308,'bouteille')
picture(1.37,3.407,1.161,.49,.511,0,2)
group('M','Cuisine • froid et étagère')
with at(3.148,.428,0,-90):
    box(0,0,.036,.657,.615,1.491,'blanc',.034)
    for z,h in [(.056,.981),(1.046,.48)]:
        box(0,-.309,z,.656,.077,h,'laque',.029)
        box(-.24,-.361,z+.089,.031,.034,.292,'inox',.008)
    for i in range(3):
        box(.181-i*.139,-.349,1.193+.105*(i%2),.12,.005,.132,['paon','ciel','rouge'][i])
with at(3.336,1.939,0,-90):
    shelf(0,0,.806,.299,1.241,4,'blanc')
    for j in range(4):
        z=.069+j*.294
        for i in range(5):
            k=random.choice(['lin','bleu','rouge','citron','brique','paon','sable','pin'])
            box(-.295+.14*i,.014,z,.123,.192,random.uniform(.142,.25),k,.007)
            box(-.295+.14*i,-.083,z+.061,.105,.004,.04,'lin')
    box(0,-.01,1.249,.435,.249,.129,'bain',.02)
    for i in range(4):oval(-.144+i*.085,0,1.379,.062,.07,.058,'citron')
table(3.248,1.139,.415,.636,.52,'miel','nappe')
cyl(.786,.243,.01,.149,.477,'acier',.174)
cyl(.786,.243,.488,.177,.04,'anthracite',.161)
group('M','Cuisine • table fleurie')
table(1.79,1.679,.842,1.418,.764,'chene','nappe')
chair(1.81,.69,179,'chene',1)
chair(2.42,1.401,-91,'chene',1)
chair(2.435,1.973,-86,'chene',1)
cyl(1.677,1.343,.776,.079,.023,'ceramique',.131)
bottle(1.719,1.699,.777,.297,'bain')
cyl(1.87,1.277,.778,.045,.089,'bleu')
cyl(1.656,2.049,.778,.079,.103,'ceramique',.147)
cyl(1.656,2.049,.88,.138,.005,'plinthe')
for i in range(5):
    u=2.4*i
    oval(1.656+.085*cos(u),2.049+.079*sin(u),.88,.047,.05,.055,['citron','olive','tomate'][i%3])
for j in range(3):
    cyl(1.98,1.58+.152*j,.777,.05,.073,'ceramique',.056)
    cyl(1.98,1.58+.152*j,.849,.049,.004,'sable')
# Salle d’eau et WC
group('M','Salle d’eau • meuble vasque')
with at(.241,6.108,0,90):
    feet(.57,.389,.15,.043,'inox')
    cab(0,0,.126,.647,.43,.664,1,'acier','inox',False)
    basin(0,0,.858,.689,.47)
    tap(.135,.147,.878)
    box(0,.213,1.131,.623,.059,.742,'blanc',.014)
    box(0,.179,1.153,.588,.012,.705,'miroir',.004)
    box(0,.139,1.109,.659,.17,.033,'blanc',.006)
    for j in range(4):bottle(.265-.086*j,.117,1.142,.158+.014*(j%2),['paon','lin','eau','bleu'][j])
    cyl(-.443,.016,0,.082,.268,'blanc',.093)
    cyl(-.443,.016,.269,.079,.005,'acier')
    shelf(.462,0,.205,.384,.825,3,'blanc')
    for j in range(3):
        for i in range(2):
            bottle(.408+.09*i,-.087,.069+j*.252,.164+i*.03,['bain','ciel','rose'][j])
group('M','Douche • receveur et paroi')
box(.658,7.23,.002,1.296,.968,.051,'acier',.012)
box(.658,7.23,.05,1.238,.916,.008,'anthracite',.004)
box(.332,7.208,.058,.132,.132,.005,'inox')
box(.52,6.759,.054,1.041,.014,1.954,'verre')
for x in [.028,1.041]:
    box(x,6.759,.057,.021,.022,1.965,'inox',.003)
box(.522,6.76,1.994,1.044,.021,.023,'inox')
box(1.04,6.86,1.998,.022,.2,.025,'inox')
box(.013,7.225,.058,.025,.954,2.201,'ivoire')
rod((.083,7.071,.91),(.083,7.402,.91),.023)
pipe([(.114,7.255,.91),(.114,7.255,1.941),(.331,7.255,1.99),(.349,7.255,1.941)],.012)
cyl(.349,7.255,1.908,.091,.032,'inox')
pipe([(.082,7.41,.907),(.123,7.39,.501),(.142,7.111,.371),(.138,7.062,1.39)],.009,'inox')
for j in range(3):bottle(.141+j*.089,7.62,.057,.221-.027*j,['paon','ciel','lin'][j])
box(1.46,6.746,.004,.722,.418,.013,'bain',.004)
for j in range(7):
    cyl(1.901-j*.032,7.656,.881,.027,1.344,'voile',.022,10)
group('M','Salle d’eau • tablette')
shelf(.967,5.699,.686,.227,.791,3,'blanc')
for j in range(4):
    bottle(.79+j*.12,5.68,.794,.137+.02*(j%3),['laque','eau','laque','paon'][j])
group('M','WC')
with at(2.563,7.218,0,90):
    box(0,.287,.02,.385,.186,.765,'ceramique',.04)
    box(0,.28,.754,.398,.199,.048,'laque',.02)
    cyl(0,.288,.804,.028,.005,'inox')
    oval(0,-.016,.26,.196,.31,.169,'ceramique',26,12)
    box(0,.026,.008,.258,.356,.261,'ceramique',.064)
    oval(0,-.069,.412,.182,.239,.032,'laque',24,10)
    oval(-.07,-.094,.44,.049,.064,.007,'eau')
    oval(.047,-.075,.44,.065,.084,.007,'bain')
cyl(2.204,7.672,0,.016,H1,'blanc')
box(3.219,6.881,.133,.234,.18,.268,'ficelle',.018)
# Palier
group('M','Palier • console et miroir octogonal')
with at(3.328,6.177,0,-90):
    cab(0,0,.068,.691,.302,.634,2,'chene')
    box(0,0,.701,.741,.339,.032,'noyer',.012)
    box(0,-.034,.733,.283,.147,.088,'coton',.013)
    rod((0,.171,1.459),(0,.127,1.459),.353,'noyer',n=8)
    rod((0,.122,1.459),(0,.114,1.459),.311,'miroir',n=8)
group('M','Aspirateur du palier')
box(3.266,4.995,.004,.22,.295,.052,'anthracite',.013)
rod((3.258,4.995,.051),(3.48,4.995,1.299),.019,'anthracite')
rod((3.314,4.995,.335),(3.37,4.995,.662),.073,'acier',.06)
pipe([(3.469,4.995,1.256),(3.364,4.995,1.187),(3.347,4.995,.93),(3.409,4.995,.85)],.018,'noir')
group('M','Palier • patère rouge')
oval(2.029,3.642,.896,.106,.075,.097,'rouge')
box(2.053,3.648,.697,.141,.064,.188,'rouge',.025)
level(0)
group('M','Banquette fleurie')
seat(3.256,1.744,2.073,-90,'tissu',3)
box(3.124,2.155,.457,.524,.479,.106,'lin',.049)
box(3.117,2.149,.561,.515,.479,.052,'paon',.019)
box(3.119,2.158,.611,.506,.469,.056,'coton',.013)
group('M','Entrée • siège et vide-poches')
with at(1.803,.306,0,180):
    feet(.825,.438,.456,.044,'noyer')
    box(0,0,.411,.859,.461,.061,'chene',.012)
    box(.111,.0,.467,.574,.43,.089,'prune',.04)
    box(.111,.17,.485,.553,.109,.274,'bordeaux',.053)
    oval(.111,.18,.72,.258,.06,.148,'prune')
    box(-.281,0,.472,.261,.414,.139,'chene',.009)
    box(-.28,-.218,.507,.212,.021,.071,'noyer',.005)
    for t in [-1,1]:
        rod((.111+.276*t,.172,.677),(.111+.276*t,-.178,.616),.029,'miel')
        cyl(.111+.276*t,-.178,.443,.018,.169,'chene')
cyl(2.337,.208,.002,.117,.372,'bronze',.129)
cyl(2.337,.208,.374,.117,.005,'palissandre')
# Râtelier et chaussures stylisées
group('M','Entrée • range-chaussures')
for z in [.044,.238,.435]:
    for j in range(5):box(1.367+.059*j,1.146,z,.019,.84,.013,'anthracite')
for y in (.743,1.546):
    for x in (1.375,1.614):
        cyl(x,y,.004,.009,.468,'noir',n=8)
    box(1.495,y,.446,.264,.017,.024,'noir')
for i in range(5):
    for s in (-1,1):
        x=1.542
        y=.905+(i%2)*.404+s*.067
        z=.062+(i//2)*.194
        oval(x,y,z+.035,.157,.059,.038,'blanc' if i%2 else 'anthracite')
        oval(x-.027,y,z+.078,.125,.055,.057,['nuit','noir','acier','daim','noir'][i])
group('M','Console en fer forgé et miroir')
with at(1.348,3.072,0,90):
    # Tablette demi-lune
    slab([(.335*cos(i*pi/20),-.305*sin(i*pi/20)) for i in range(21)],.791,.034,'sable')
    for s in [-1,1]:
        pipe([(s*.113,-.217,.014),(s*.093,-.206,.21),(s*.139,-.195,.434),(s*.237,-.155,.694),(s*.257,-.141,.79)],.009,'noir')
        cyl(s*.245,-.014,.003,.008,.794,'noir',n=8)
        box(s*.191,0,.819,.021,.038,1.031,'noir')
        for z in [1.01,1.314,1.631]:
            pipe([(s*(.203+.032*sin(i*pi/7)),-.02,z+.147*cos(i*pi/14)) for i in range(15)],.005,'noir',6)
        for z in [.688,.115,1.854]:
            pipe([(s*(.144+.08*cos(i*.29)*(1-i/36)),-.127 if z<.8 else -.021,z+.074*sin(i*.29)*(1-i/36)) for i in range(32)],.0046,'noir',6)
    for z in [.825,1.845]:
        box(0,0,z,.412,.035,.021,'noir',.003)
    box(0,0,.841,.364,.02,1.005,'miroir')
    pipe([(-.106,-.01,1.856),(0,-.01,1.936),(.106,-.01,1.856)],.008,'noir')
group('M','Pied des marches')
box(2.394,3.969,.002,.313,.68,.013,'brun',.003)
for i in range(8):
    for s in [-1,1]:
        rod((2.394,3.671+i*.078,.017),(2.394+s*.132,3.728+i*.078,.017),.006,'paille',n=6)
with at(3.452,3.846,0,15):
    cyl(0,0,.013,.028,1.804,'chene')
    for i in range(4):
        with at(a=90*i):
            rod((0,0,.181),(.209,0,.022),.025,'chene')
            rod((0,0,1.527),(.194,0,1.673),.023,'miel')
            oval(.184,0,1.677,.036,.036,.036,'noyer')
    box(.111,.027,.698,.257,.388,.862,'nuit',.071)
    box(-.031,-.154,.756,.297,.096,.783,'anthracite',.041)
# Buanderie
group('M','Buanderie • évier')
with at(1.063,6.547,0,90):
    box(0,.248,.84,2.058,.048,.464,'ardoise')
    box(-.51,0,.839,.999,.536,.045,'ardoise',.009)
    box(.975,0,.832,.178,.536,.048,'ardoise')
    basin(.442,0,.866,.895,.524,'inox')
    tap(.385,.174,.893)
    cab(.464,.0,.074,.814,.461,.651,2,'blanc','inox')
    box(-.59,0,0,.747,.472,.085,'ombre')
    box(-.685,.115,.892,.259,.166,.133,'ficelle',.016)
    for i in range(4):bottle(-.41+.082*i,.128,.891,.194+.044*(i%2),['eau','rouge','lin','paon'][i])
    bottle(.858,.038,.892,.293,'vert')
group('M','Buanderie • machine sous l’escalier')
box(1.706,4.943,.018,.498,.594,.831,'blanc',.036)
box(1.706,4.943,.843,.504,.612,.048,'laque',.012)
box(1.706,4.96,.89,.394,.43,.012,'noir',.005)
box(1.706,4.731,.89,.46,.046,.414,'blanc',.02)
box(1.706,4.761,.93,.369,.017,.334,'plinthe',.007)
for j in range(4):box(1.574+j*.087,4.775,1.016,.031,.009,.149,'acier',.004)
box(1.684,5.166,.902,.223,.181,.031,'tomate',.012)
box(1.684,5.254,.568,.223,.035,.352,'tomate',.013)
group('M','Buanderie • étendoir')
with at(2.274,6.583,0,-12):
    for s in (-1,1):
        for t in (-1,1):
            rod((s*.449,t*.277,.017),(-s*.459,t*.277,.929),.013,'bleu')
            rod((s*.469,t*.277,.926),(.751*s,.277*t,1.084),.01,'inox')
        box(0,.277*s,.923,.941,.025,.02,'blanc',.003)
        box(s*.748,0,1.08,.023,.578,.021,'inox')
    for i in range(8):
        y=-.257+i*.073
        rod((-.46,y,.932),(.46,y,.932),.006,'inox',n=6)
        x=-.121+.107*(i%3)
        f=random.uniform(.361,.735)
        k=['bleu','anthracite','paon','blanc','nuit','acier','bordeaux','nuit'][i]
        box(x,y,.942-f,.55,.033,f,k,.011)
        box(x,y-.018,.997-f,.537,.004,.009,'sable')
    for i in [-1,1]:
        box(.675*i,0,.397,.034,.447,.658,'anthracite',.013)
        box(.675*i,.007,.444,.035,.394,.019,'acier')
group('M','Buanderie • rangements')
with at(3.375,7.297):
    cab(0,0,.026,.594,.527,.768,1,'anis','acier',False)
    box(0,-.273,.664,.594,.034,.131,'anis',.003)
    box(0,0,.789,.6,.54,.049,'anis',.005)
    box(0,-.303,.728,.161,.017,.019,'acier')
    with at(0,0,.797):
        shelf(0,0,.589,.452,.561,2,'miel')
        for j in range(2):
            for i in range(6):
                box(-.12+.235*(j%2),-.074,.073+j*.25+i*.027,.282,.299,.025,['lin','sable','paon','nuit'][i%4])
        cyl(0,0,.564,.153,.102,'eau',.212)
        cyl(0,0,.666,.203,.007,'paon')
chair(3.355,6.288,-90,'miel')
box(3.334,6.289,.483,.377,.5,.21,'eau',.054)
box(3.334,6.289,.68,.322,.443,.023,'paon',.011)
for j in range(8):
    box(3.146,6.13+j*.044,.565,.01,.021,.062,'bain',.003)
table(1.274,5.843,.72,.518,.699,'blanc')
cyl(1.316,5.902,.703,.087,.064,'rouge',.13)
group('A','Buanderie • tuyauterie')
pipe([(.83,7.542,2.08),(3.611,7.542,2.08),(3.611,7.53,1.813)],.051,'plinthe')
pipe([(1.935,7.585,.006),(1.935,7.585,2.047),(1.935,7.491,2.176)],.043,'blanc')
if 'caps' in args:
    import json
    lookup={ob:k for (l,k,nom),ob in parts.items()}
    (PATH/'geometry.json').write_text(json.dumps([[l,lookup[ob],*a] for l,ob,a in boxes]))
    sys.exit(0)
exec(compile((PATH/'studio.py').read_text('utf8'),'studio.py','exec'))
