# Run only in a separate factory-default background process. Writes coach/ under the working directory.
import bpy as b, os,sys,random,math,warnings
from math import pi,sin,cos,tau,sqrt,exp
from mathutils import Vector as V
warnings.simplefilter('ignore',DeprecationWarning)
rng=random.Random(1402); U=rng.uniform
if not b.app.background or b.data.filepath:
 raise RuntimeError("Use a fresh Blender background process")
os.mkdir("coach")
s=b.context.scene
b.ops.object.select_all(action='SELECT');b.ops.object.delete()
s.render.engine='CYCLES';s.render.resolution_percentage=100
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.fps=24
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.film_transparent=False;s.frame_start=1;s.frame_end=240
nt=s.world.node_tree;nt.nodes['Background'].inputs[0].default_value=(.11,.21,.29,1)
def mat(name,c,metal=0,rough=.42,e=0,tex=0):
 m=b.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;n=nt.nodes['Principled BSDF'];f=n.inputs
 f['Base Color'].default_value=(*c,1);f['Metallic'].default_value=metal;f['Roughness'].default_value=rough
 f['Emission Color'].default_value=(*c,1);f['Emission Strength'].default_value=e
 if tex:
  a=nt.nodes.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=tex;a.inputs['Detail'].default_value=5
  ramp=nt.nodes.new('ShaderNodeValToRGB');el=ramp.color_ramp.elements
  el[0].position=.26;el[0].color=(*(i*.23 for i in c),1);el[1].position=.72;el[1].color=(*(i*1.34 for i in c),1)
  nt.links.new(a.outputs[0],ramp.inputs[0]);nt.links.new(ramp.outputs[0],f['Base Color'])
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value= .33;bump.inputs['Distance'].default_value=.09
  nt.links.new(a.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],f['Normal'])
 return m
steel=mat('Satin nickel',(.37,.45,.47),.69,.24)
ink=mat('Midnight lacquer',(.013,.028,.048),.56,.26)
light=mat('Warm lights',(1,.49,.105),0,.21,6)
ice=mat('Ice',(.21,.9,1),0,.19,2.9)
def obj(name,data,loc,parent=None):
 o=b.data.objects.new(name,data);s.collection.objects.link(o);o.parent=parent;o.location=loc;return o
def group(name,p=None):return obj(name,None,(0,0,0),p)
def mesh(name,vs,fs,m,p=None,smooth=False,bev=0):
 a=b.data.meshes.new(name);a.from_pydata(vs,[],fs);a.update();a.materials.append(m)
 if smooth:
  for f in a.polygons:f.use_smooth=True
 o=obj(name,a,(0,0,0),p)
 if bev:
  q=o.modifiers.new('Soft bevel','BEVEL');q.width=bev;q.segments=2
 return o
def aim(o,d):o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler()
def lamp(typ,loc,c,w,size=1,d=(0,0,-1),p=None,angle=.8):
 a=b.data.lights.new(typ,typ);a.energy=w;a.color=c
 if typ=='AREA':a.shape='DISK';a.size=size
 if typ=='SPOT':a.spot_size=angle;a.spot_blend=.62
 if typ in ('SPOT','POINT'):a.shadow_soft_size=size
 o=obj(typ,a,loc,p);aim(o,d);return o
def grid(n,k):return [(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]
cache={}
def ball(pos,r,m,p=None,order=24):
 key=(m,order)
 if key not in cache:
  n=order;k=n//2
  vs=[(cos(j*tau/n)*sin(i*pi/k),sin(j*tau/n)*sin(i*pi/k),-cos(i*pi/k)) for i in range(k+1) for j in range(n)]
  o=mesh(m.name,vs,grid(k+1,n),m,p,True);cache[key]=o.data
 else:o=obj(m.name,cache[key],pos,p)
 o.location=pos;o.scale=r if type(r) in (list,tuple) else (r,r,r);return o
def box(pos,r,m,p=None,bev=.025):
 vs=[(x*r[0],y*r[1],z*r[2]) for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 o=mesh('Panel',vs,grid(2,4)+[(3,2,1,0),(4,5,6,7)],m,p,False,bev);o.location=pos;return o
def tube(pts,r,m,p=None):
 c=b.data.curves.new('Trim','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2
 a=c.splines.new('POLY');a.points.add(len(pts)-1)
 for t,v in zip(a.points,pts):t.co=(*v,1)
 c.materials.append(m);return obj('Trim',c,(0,0,0),p)
def ring(pos,r,w,m,p=None,axis='y'):
 x,y,z=pos;pts=[]
 for i in range(65):
  a=tau*i/64;c=r*cos(a);h=r*sin(a);pts.append((x+c,y,z+h) if axis=='y' else ((x,y+c,z+h) if axis=='x' else (x+c,y+h,z)))
 return tube(pts,w,m,p)
s.render.film_transparent=True
s.cycles.samples=12;s.cycles.max_bounces=3;s.cycles.use_denoising=False
s.render.resolution_x=640;s.render.resolution_y=240
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.frame_start=1;s.frame_end=21
ivory=mat('Pearl ceramic',(.72,.78,.72),.42,.26,.06,14)
honey=mat('Amber coachwork',(.98,.36,.025),.42,.23,.14,9)
trim=mat('Brushed edge',(.19,.32,.36),.7,.26)
turq=mat('Running light',(.04,.81,1),.3,.18,4)
red=mat('Port',(1,.03,.001),.1,.2,8)
window=mat('Honey windows',(1,.56,.155),.1,.34,3.3)
shadow=mat('Interior',(.042,.023,.01),.1,.35,.05)
seat=mat('Rear seat',(.28,.09,.036),.1,.4,.25)
sky=mat('Cockpit',(.017,.26,.36),.61,.10,.23)
def panel(pos,dim,m,bv=.035):
 a=box(pos,dim,m,None,bv)
 a.modifiers[0].segments=5
 return a
# streamlined spine and pressure hull
panel((0,0,.008),(3.82,.90,.18),ink,.16)
panel((0,0,.153),(3.97,.935,.097),trim,.085)
panel((0,0,.24),(3.94,.96,.049),honey,.045)
panel((0,0,.34),(3.65,.97,.145),ink,.12)
panel((.03,0,.913),(3.18,.976,.705),ivory,.385)
panel((.03,0,1.05),(3.21,.997,.46),ink,.23)
panel((.05,0,1.499),(3.2,.953,.134),honey,.122)
panel((.05,0,1.596),(3.12,.86,.091),ivory,.088)
for end in [-1,1]:
 x=3.08*end
 ball((x,0,.758),(1.26,.97,.535),ivory,None,64)
 ball((x,0,1.047),(.99,.905,.507),ink,None,64)
 ball((x,0,1.084),(.962,.925,.449),sky,None,64)
 for k in [0,.50,.94]:
  tube([(x+end*k*(1-.39*a*a),-.932*sqrt(max(.002,1-k*k*.97))*cos(a),1.078+.455*sin(a)) for a in [i*.082 for i in range(-12,17)]],.032,trim)
 tube([(x+end*1.23*cos(a),-.98*sin(a),.722-.041*cos(a)) for a in [i*.04 for i in range(42)]],.047,honey)
 ball((end*4.282,-.21,.75),(.104,.142,.074),red if end>0 else ice)
 ball((end*3.96,-.606,.579),(.101,.089,.054),ice)
# tiny commuters in warm glass, individually lit
for i in range(9):
 x=(i-4)*.65
 if i==4:
  panel((x,-1.001,.932),(.29,.051,.54),honey,.046)
  panel((x,-1.055,.944),(.234,.024,.474),ink,.021)
  for j in [-1,1]:
   panel((x+.114*j,-1.087,1.107),(.089,.016,.236),window,.012)
   panel((x+.114*j,-1.087,.671),(.092,.014,.148),trim,.012)
  continue
 panel((x,-.984,1.045),(.294,.05,.344),trim,.049)
 panel((x,-1.01,1.047),(.254,.049,.308),window,.047)
 panel((x,-1.069,1.289),(.231,.015,.028),light,.014)
 # seated adult figures behind the sill
 if i not in [1,6]:
  a=x+U(-.102,.086);h=U(.97,1.088)
  ball((a,-1.073,h),(.085,.027,.097),shadow)
  ball((a+.032,-1.07,h-.195),(.151,.025,.135),shadow)
  ball((a-.059,-1.076,h-.016),(.044,.019,.041),shadow)
  panel((a+.108,-1.091,.844),(.05,.022,.102),seat,.02)
 panel((x,-1.09,.773),(.258,.021,.028),ink,.015)
for i in [-1,1]:
 panel((i*1.671,-.951,.526),(1.313,.047,.043),trim,.032)
 panel((i*1.671,-.993,.534),(1.18,.018,.022),turq,.017)
 panel((i*2.206,0,1.741),(.75,.56,.117),trim,.10)
 for j in range(9):
  panel((i*2.215+(j-4)*.131,0,1.851),(.037,.447,.026),steel,.022)
 # saddle locks and articulated knuckles
 for j in [-1,1]:
  panel((i*2.47,j*.879,.076),(.274,.277,.244),ink,.099)
  panel((i*2.47,j*1.1,.073),(.204,.092,.223),honey,.071)
 ring((i*2.47,-1.187,.058),.12,.043,steel)
 ball((i*2.47,-1.202,.058),(.069,.019,.069),turq)
 for k in [-1,1]:
  tube([(i*2.47+.28*k,-.975,.05),(i*2.47+.5*k,-.975,.403)],.063,steel)
panel((0,0,1.737),(.872,.53,.132),ink,.123)
ball((-.095,0,1.85),(.721,.527,.256),sky,None,48)
tube([(.49,0,1.864),(.674,0,2.22)],.034,steel)
ball((.674,0,2.22),.066,red)
for j in range(2):
 tube([(-1.23+.27*j,0,1.69),(-1.08+.27*j,0,2.06+.21*j)],.024,steel)
lamp('AREA',(-2,-4,6),(.67,.92,1),720,6,(2,4,-6))
lamp('AREA',(1,2,4),(.21,.85,1),955,4,(-1,-2,-4))
lamp('AREA',(0,-6,.5),(.68,.79,1),100,4,(0,6,0))
b.ops.object.camera_add()
cam=s.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=10
def turn(scene):
 a=(scene.frame_current-15)*pi/60
 cam.location=(13*sin(a),-13*cos(a),.89-1.1+.65*scene.frame_current/21)
 aim(cam,V((0,0,.89))-cam.location)
b.app.handlers.frame_change_pre.append(turn)
s.render.filepath=os.path.abspath('coach')+os.sep
b.ops.render.render(animation=True)
