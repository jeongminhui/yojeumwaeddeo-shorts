"""Miniature sets for the Korean Happy Meal Short. blender -b -t 8 -P sets.py -- food street toys"""
import bpy as B, math as M, mathutils as V, random as R, os,sys
from math import pi, sin,cos
from mathutils import Vector as P
from pathlib import Path
out=Path(__file__).resolve().parent/'art'
out.mkdir(exist_ok=True)
R.seed(398)
def clear():
 global sc,mat
 B.ops.wm.read_factory_settings(use_empty=True);sc=B.context.scene
 sc.render.engine="CYCLES";sc.cycles.samples=int(os.getenv('SAMPLES','32'));sc.cycles.use_denoising=False
 sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
 sc.cycles.use_adaptive_sampling=True
 sc.render.resolution_x=1300;sc.render.resolution_y=1370;sc.render.resolution_percentage=int(os.getenv('SIZE','100'))
 sc.render.film_transparent=False;sc.render.image_settings.file_format='PNG'
 sc.view_settings.view_transform="AgX";sc.view_settings.look='AgX - Medium High Contrast'
 sc.world=B.data.worlds.new("Fill");sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.34,.42,.62,1);sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.4
 mat={}
def rgb(h):
 h=h.replace('#','');return tuple((int(h[n:n+2],16)/255)**2.2 for n in [0,2,4])
def material(h,rough=.42,metal=0,glow=0,bump=0):
 if not isinstance(h,str):return h
 key=(h,rough,metal,glow,bump)
 if key in mat:return mat[key]
 a=B.data.materials.new(h);a.use_nodes=True;bs=a.node_tree.nodes.get("Principled BSDF")
 bs.inputs['Base Color'].default_value=(*rgb(h),1)
 bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if glow:
  bs.inputs["Emission Color"].default_value=(*rgb(h),1);bs.inputs["Emission Strength"].default_value=glow
 if bump:
  n=a.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=55;n.inputs['Detail'].default_value=3
  bm=a.node_tree.nodes.new('ShaderNodeBump');bm.inputs['Strength'].default_value=bump;bm.inputs['Distance'].default_value=.037
  a.node_tree.links.new(n.outputs['Fac'],bm.inputs['Height']);a.node_tree.links.new(bm.outputs['Normal'],bs.inputs['Normal'])
 mat[key]=a;return a
def link(a):sc.collection.objects.link(a);return a
def finish(a,c,bevel=0,smooth=False):
 if c:a.data.materials.append(material(c))
 if bevel:
  mod=a.modifiers.new('Soft edges','BEVEL');mod.width=bevel;mod.segments=4;mod.harden_normals=True
  a.modifiers.new('Normals','WEIGHTED_NORMAL')
 if smooth:
  for f in a.data.polygons:f.use_smooth=True
 return a
def mesh(pts,faces,c,bev=0,smooth=False):
 data=B.data.meshes.new('Geometry');data.from_pydata(pts,[],faces);data.update()
 a=link(B.data.objects.new('Model',data));return finish(a,c,bev,smooth)
def box(p,size,c,b=.03,rot=(0,0,0)):
 x,y,z=[v/2 for v in size]
 pts=[(i*x,j*y,k*z) for k in [-1,1] for j in [-1,1] for i in [-1,1]]
 a=mesh(pts,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],c,b);a.location=p;a.rotation_euler=rot;return a
def ball(p,sz,c,rot=(0,0,0),n=24):
 B.ops.mesh.primitive_uv_sphere_add(segments=n,ring_count=max(8,n//2),location=p);a=B.context.object
 a.scale=sz;a.rotation_euler=rot;return finish(a,c,0,True)
def cyl(p,r,d,c,b=.012,rot=(0,0,0),r2=None):
 B.ops.mesh.primitive_cone_add(vertices=48,radius1=r,radius2=r2 if r2!=None else r,depth=d,location=p)
 a=B.context.object;a.rotation_euler=rot;return finish(a,c,b,True)
def line(ps,w,c):
 d=B.data.curves.new("Line","CURVE");d.dimensions='3D';d.bevel_depth=w;d.bevel_resolution=3;d.use_fill_caps=True
 l=d.splines.new('POLY');l.points.add(len(ps)-1)
 for p,q in zip(ps,l.points):q.co=(*p,1)
 a=link(B.data.objects.new("Piping",d));d.materials.append(material(c));return a
def sign(p,t,sz,c,z=0):
 d=B.data.curves.new('type','FONT');d.body=t;d.align_x='CENTER';d.align_y='CENTER';d.extrude=.006;d.bevel_depth=0;d.size=sz
 d.font=B.data.fonts.load('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',check_existing=True)
 a=link(B.data.objects.new('Lettering',d));a.location=p;a.rotation_euler=(pi/2,0,z);d.materials.append(material(c));return a
def point(a,t):a.rotation_euler=(P(t)-a.location).to_track_quat('-Z','Y').to_euler()
def light(p,t,e,sz,h):
 d=B.data.lights.new('Softbox',type='AREA');d.energy=e;d.shape='DISK';d.size=sz;d.color=rgb(h)
 a=link(B.data.objects.new('Light',d));a.location=p;point(a,t)
def camera(pos,t,lens=50,ap=0):
 d=B.data.cameras.new("Miniature");d.lens=lens
 a=link(B.data.objects.new('Cam',d));a.location=pos;point(a,t);sc.camera=a
 if ap:d.dof.use_dof=True;d.dof.focus_distance=(P(t)-P(pos)).length;d.dof.aperture_fstop=ap;d.dof.aperture_blades=8
def render(name):
 sc.render.filepath=str(out/(name+'.png'));B.ops.render.render(write_still=True)
def revolving(p,prof,c,n=64,fuzz=0):
 pts=[];fs=[]
 for k,(r,z) in enumerate(prof):
  for j in range(n):
   a=j*2*pi/n;rr=r*(1+fuzz*R.uniform(-.4,.4));zz=z+fuzz*R.uniform(-.22,.22)
   pts.append((p[0]+rr*cos(a),p[1]+rr*sin(a),p[2]+zz))
   if k:
    i=(k-1)*n+j;ii=(k-1)*n+(j+1)%n
    fs.append((i,ii,ii+n,i+n))
 return mesh(pts,fs,c,0,True)
def burger(x,y,z):
 p=(x,y,z)
 revolving(p,[(0,.02),(.75,.02),(.86,.06),(.92,.11),(.926,.2),(.893,.27),(0,.27)],material('E7923C',.47,bump=.44))
 revolving(p,[(0,.25),(.87,.242),(.96,.29),(.964,.39),(.93,.46),(0,.46)],material('622C1B',.65,bump=.92),96,.083)
 # Soft lettuce ribbons
 for k in range(2):
  pts=[];faces=[];n=144
  for i in range(n):
   t=i*2*pi/n
   for j in range(4):
    r=.52+j*.159+.036*sin(9*t+k)+.03*sin(21*t+.31*k)
    pts.append((x+r*cos(t),y+r*sin(t),z+.454+.04*k+.014*j+.018*j*sin(12*t+k)+.012*j*sin(6*t+2*k)))
    if j>0:
     q=4*i+j;u=4*((i+1)%n)+j
     faces.append((q-1,q,u,u-1))
  a=mesh(pts,faces,['68AA20','A1C844'][k],0,True);m=a.modifiers.new('Ruffle','SOLIDIFY');m.thickness=.024
 cyl((x,y,z+.578),.919,.131,material('D32E15',.31),.045)
 # Wavy slice of cheese
 pts=[];fs=[];N=29
 for j in range(N):
  for i in range(N):
   a=(i/(N-1)-.5)*1.71;b=(j/(N-1)-.5)*1.71;theta=.72
   pts.append((x+cos(theta)*a+sin(theta)*b,y+sin(theta)*a-cos(theta)*b,z+.667-2.12*max(0,(a*a+b*b)**.5-.80)**2))
   if i*j:
    q=j*N+i;fs.append((q,q-1,q-N-1,q-N))
 ch=mesh(pts,fs,'FFB401',0,True);mod=ch.modifiers.new('Cheddar','SOLIDIFY');mod.thickness=.038
 revolving(p,[(0,.678),(.8,.673),(.91,.693),(.968,.723)]+[(.971*cos(t*pi/28),.769+.605*sin(t*pi/28)) for t in range(15)],material('DB7826',.4,bump=.42))
 for k in range(57):
  t=k*2.4;r=.85*M.sqrt((k+.5)/58);a=ball((x+r*cos(t),y+r*sin(t),z+.769+.605*M.sqrt(1-(r/.97)**2)+.012),(.023,.061,.013),'FFE8AF',n=12)
  a.rotation_euler=(P((r*cos(t),r*sin(t),1.55*M.sqrt(1-(r/.97)**2))).to_track_quat('Z','Y') @ V.Euler((0,0,R.random()*pi)).to_quaternion()).to_euler()
def meal():
 R.seed(398)
 clear()
 # Scarlet tray, paper liner, counter and out-of-focus back bar.
 box((0,0,-.28),(26,22,.54),material('ECB078',.26),.04)
 box((0,-.12,.051),(4.46,3.35,.135),'A01810',.065)
 box((0,-.12,.127),(4.23,3.1,.03),'FFF2CE',.012)
 for y in [-1.76,1.52]:box((0,y,.145),(4.4,.088,.15),'C82513',.042)
 for x in (-2.18,2.18):box((x,-.12,.145),(.09,3.24,.15),'C82513',.042)
 for i in range(11):box((-1.94+i*.38,-1.48,.145),(.19,.26,.005),'F8C9AA',0)
 burger(-.44,-.60,.15)
 # Takeout fries
 x,y=1.1,.26
 box((x,y,.711),(1.12,.70,1.11),'D7190F',.098)
 for j in range(25):
  l=R.uniform(.8,1.42)
  box((x+(j%5-2)*.177,y+(j//5-2)*.106,1.11+l/2),(.132,.121,l),R.choice(['FFBF38','FEB62D','FDD467']),.026,(R.uniform(-.105,.105),.087*(j%5-2)+R.uniform(-.117,.117),R.random()))
 for xx,yy,angle in [(1.18,-1.24,1.405),(1.34,-.929,1.392),(1.21,-.617,1.47)]:
  box((xx,yy,.204),(.128,1.06,.114),'FFBF36',.018,(0,0,angle))
 box((1.38,-.95,.314),(.132,1.02,.112),'FFCD55',.014,(0,0,-.374))
 # soda cup
 x,y=-1.14,.688
 cyl((x,y,1.19),.43,2.08,'FFF4D9',.022,r2=.575)
 cyl((x,y,1.38),.495,.49,'FA4933',.012,r2=.534)
 cyl((x,y,2.251),.611,.1,'FFF8EC',.024)
 cyl((x,y,2.323),.53,.076,'FFECCE',.017)
 cyl((x-.094,y,2.706),.057,.975,'EE3027',.009,(0,-.235,0))
 for j in range(4):cyl((x-.06-j*.044,y,2.523+j*.182),.058,.073,'FFF7F0',.004,(0,-.235,0))
 for i in range(8):
  box((-6+1.6*i,5,3),(1.49,.4,8),['841705','AA1D0E'][i%2])
  cyl((-6+1.6*i,4.66,2.68),.27,.21,material('FFCB60',glow=6),.02,(pi/2,0,0))
 box((0,4.5,1.69),(20,.2,.23),material('FFD754',glow=4))
 camera((2.56,-8.66,4.19),(0,-.23,1.34),62,.64)
 light((-3,-4,6),(0,0,1),700,4,'FFEDD7');light((3,2,5),(0,0,1),900,3,'FFD391');light((4,-4,3),(0,0,1),200,4,'C4DDFF')
 render('lunch')
 if 'onlyLunch' in sys.argv:return
 camera((1.2,-5.86,2.3),(-.42,-.42,.926),78,.48);render('macro')
if 'food' in sys.argv:meal()

def umbrella(x,y,h,col,tilt):
 # a set of ribbed canopies over each shopper on the pavement
 n=64;end=pi*2
 def loc(a,r):
  u=.787*r*(1-.045*(r**4)*cos(8*a));dx=u*cos(a);dy=u*sin(a)
  return (x+dx,y+dy,h+.412*cos(r*1.485)-dx*tilt+.042*cos(8*a)*r**5)
 for i in range(8):
  pts=[];fs=[]
  for j in range(9):
   for k in range(10):
    pts.append(loc((i*8+j+.5)*end/n,k/9))
    if k*j:
     t=j*10+k;fs.append((t-11,t-10,t,t-1))
  ob=mesh(pts,fs,material(col,.31),0,True);ob.modifiers.new("Canopy","SOLIDIFY").thickness=.014
  line([loc((i*8+.5)*end/n,k/12) for k in range(13)],.0065,'4C4650')
 line([loc((j+.5)*end/n,1) for j in range(n+1)],.01,col)
 cyl((x,y,h+.443),.034,.11,'34384B')
 cyl((x,y,h-.43),.018,.96,'A7A2B1')
def person(x,y,coat,hat,high,tilt):
 skin=R.choice(['D9915D','FCB284','B97352'])
 for j in [-1,1]:
  xx=x+j*.118;yy=y+j*.053
  cyl((xx,yy,.356),.078,.555,'23304A',.025)
  box((xx+.01,yy+.05,.128),(.189,.324,.165),'101827',.071)
  box((xx+.01,yy+.05,.072),(.203,.328,.054),'EDE9DC',.023)
 # Quilted coat, sleeves and scarf
 for j in range(5):
  ball((x,y,.672+j*.116),(.317-j*.006,.253-j*.005,.191),coat)
 for j in [-1,1]:
  ball((x+j*.277,y+.036,.932),(.103,.148,.302),coat,rot=(.38,.02*j,0))
  ball((x+j*.271,y+.145,.706),(.081,.075,.094),skin)
 ball((x,y,1.386),(.227,.211,.245),skin)
 ball((x,y-.065,1.447),(.241,.213,.239),'341D1A')
 ball((x,y,1.245),(.278,.255,.105),R.choice(['F5AA43','FBECDD','C6242B']))
 umbrella(x+.04,y+.18,high,hat,tilt)
def street():
 R.seed(533);clear();sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.19
 dark='1A2A41';warm=material('FFBF67',glow=3.1)
 for j in range(14):
  for i in range(22):
   box(((i-11)*1.04+(j%2)*.52,(j-8)*1.04,-.057),(1.033,1.033,.106),material(R.choice(['364055','536282','495569']),.17,.27,bump=.108),.016)
 box((0,3,3.32),(22,1.82,8),dark)
 for x in range(-9,10,2):
  box((x,2.03,1.442),(1.944,.12,2.86),material(R.choice(['FFC974','FFA861','F9BB64']),glow=1.28))
  box((x,1.91,.46),(1.94,.24,.841),'572B26')
  for i in [-1,1]:
   box((x+i*.954,1.88,1.525),(.092,.31,3.03),dark)
   box((x+i*.51,1.90,2.318),(.79,.087,.565),material('FFF0B6',glow=1.8))
   box((x+i*.51,1.82,2.273),(.55,.051,.067),material('EF4A25',glow=.15))
   box((x+i*.51,1.82,2.42),(.38,.05,.056),material('78281A'))
  box((x,1.84,1.897),(2,.12,.062),'481F19')
  for xx in [x-.63,x+.18]:cyl((xx,1.56,1),.081,1.8,'2A243A',.02)
 box((.65,1.57,1.465),(2.59,.35,2.927),'192134')
 for x in [.06,1.25]:
  box((x,1.29,1.41),(1.094,.23,2.59),material('815C41',glow=.61))
  box((x+(.45 if x<1 else -.45),1.124,1.31),(.071,.15,.77),'DFDDCF')
  box((x,1.15,.236),(1.117,.043,.205),'31324A')
 box((0,1.572,3.508),(21,1.4,1.088),material('CF140D',.314))
 box((0,1.488,4.052),(21,1.642,.11),material('FFBA2D',glow=3.8))
 box((0,1.386,2.956),(21,1.56,.088),material('FFBA2D',glow=2.7))
 for j in range(-6,7):
  box((j*1.52,1.11,5.25),(1.35,.6,1.72),'21283A')
  box((j*1.52,.798,5.01),(.94,.12,1.14),material(R.choice(['272842','334366','835541']),glow=.45))
 sign((.404,.824,3.518),"McDonald's",.925,material('FFF4D8',glow=2))
 # Embossed pickup lanes
 for x in [-4.5,4.6]:
  box((x,1.29,1.53),(.719,.19,.537),'EC3330')
  sign((x,1.183,1.53),'24h',.333,'FFEEBC')
 palette=['182B47','234A70','EE322A','FFB716','17605F','7387B8','B52B42','274776']
 places=[(.43,.299),(-.54,-.965),(-2.124,-1.08),(-3.75,-1.105),(-5.39,-1.16),(-6.96,-1.24),(-7.326,-2.94),(-5.72,-3.152),(-3.98,-3.07),(-2.33,-3.16),(-.72,-3.07),(.88,-3.054),(2.5,-3.188),(3.78,-3.165),(5.42,-3.04)]
 for i,(x,y) in enumerate(places):
  person(x,y,R.choice(['F2BC3A','476383','CC4326','7693A7','F9ECE2','2B3641']),palette[[3,2,1,4,6,0,5,1,2,7,5,3,1,2,4][i]],R.uniform(1.61,1.86),R.uniform(-.15,.19))
 light((-.3,.71,2.811),(-.3,-1.84,.4),288,3.8,'FFBB68')
 light((-3,-3,8),(0,0,0),800,5,'8BAAFF')
 light((6,-4,7),(0,1,1),620,4,'AEC5FF')
 light((-5,.63,2.80),(-5,-2.68,1.25),290,4,'FF9B4F')
 camera((4.04,-10.7,6.54),(-.25,-.22,2.01),54,1.12);render('queue2')
 camera((-4.9,-6.48,3.468),(.0,.29,2.27),49,.83);render('counter2')
 camera((1.18,-7.04,10.1),(-2.48,-1.74,1.32),56,.98);render('line2')
if 'street' in sys.argv:street()
def carton(x,y,s):
 # Red carry carton. No character illustration.
 def v(X,Y,Z):return (x+s*X,y+s*Y,s*Z)
 red=material('DC170D',.36,bump=.08);yel='FFC807'
 box(v(0,0,.722),(1.91*s,1.43*s,1.457*s),red,.04*s)
 pts=[v(u,w,z) for z,a,b in [(1.416,.95,.71),(1.959,.939,.055)] for u,w in [(-a,-b),(a,-b),(a,b),(-a,b)]]
 mesh(pts,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(0,3,2,1)],'E02314',.02*s)
 box(v(0,0,2.016),(1.858*s,.093*s,.23*s),'D71B0E',.03*s)
 for dx in [-.311,.311]:
  line([v(dx-.311*cos(i*pi/40),0,2.105+.655*sin(i*pi/40)) for i in range(41)],.064*s,yel)
 line([v(.65*sin(a),-.721,.909-.543*cos(a)) for a in [i*.041 for i in range(-26,27)]],s*.048,material('FFF9E9',glow=.16))
 for side in [1,-1]:
  ball(v(side*.576,-.725,.65),(.081*s,.022*s,.036*s),'FFF9E9',rot=(0,.45*side,0))
def gift(x,y,s,col,rib):
 def v(a,b,c):return x+a*s,y+b*s,c*s
 box(v(0,0,.54),(s,s,s*1.08),col,.088*s)
 box(v(0,0,.973),(1.067*s,1.067*s,.235*s),col,.042*s)
 for a in [0,pi/2]:box(v(0,0,.56),(.16*s,1.015*s,1.106*s),rib,.015*s,(0,0,a))
 for a in [0,pi/2]:box(v(0,0,.98),(.18*s,1.085*s,.25*s),rib,.032*s,(0,0,a))
 for d in [-1,1]:
  line([v(d*(.143+.141*cos(i*pi/20)),.015,1.213+.096*sin(i*pi/20)+.074*cos(i*pi/20)) for i in range(41)],s*.037,rib)
 ball(v(0,0,1.175),(.093*s,.072*s,.075*s),rib)
def toys():
 clear();R.seed(377)
 box((0,0,-.10),(30,23,.2),material('E4AC63',.27),.04)
 box((0,4.31,3),(20,.3,10),'D75628')
 for i in range(-6,7):
  x=i*1.072
  box((x,3.944,3),(.838,.32,8),'D0280C' if i%2==0 else 'AE2214',.146)
  cyl((x,3.77,2.64),.147,.1,material('FFDE7B',glow=4),.036,(pi/2,0,0))
 box((0,3.673,1.121),(25,.20,.27),material('FFBC47',glow=3.3),.085)
 light((-3.62,-4,7),(0,0,1),790,4,'FFF2DC');light((2,1.9,4.6),(0,0,.76),475,2.91,'FFE899');light((3,-3,3),(0,0,1),153,4,'DDE5FF')
 carton(-.37,.154,1.128)
 camera((2.86,-7.23,3.12),(-.372,.01,1.475),65,.55);render("carton")
 gift(1.031,-.702,1.102,'FFD119','BF1518')
 camera((2.641,-7.16,3.36),(.121,-.232,1.331),55,.75);render("present")
 camera((1.221,-4.29,1.805),(.948,-.661,.783),63,.63);render("detail")
if 'toys' in sys.argv:toys()
