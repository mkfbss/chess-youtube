import bpy as b, math, sys, os
from mathutils import Vector
from math import sin, cos, pi
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=14;sc.cycles.max_bounces=3;sc.cycles.use_denoising=False
sc.render.resolution_x=900;sc.render.resolution_y=1400;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=96
sc.world=b.data.worlds.new('Midnight');sc.world.color=(.016,.009,.017)
sc.view_settings.look='AgX - Medium High Contrast'
def material(name,color,metal,rough):
 m=b.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 return m
ebony=material('obsidian',(.023,.018,.026),.38,.21)
ivory=material('porcelain',(.87,.63,.37),.18,.22)
gold=material('gold',(.87,.41,.09),.84,.18)
stone=material('slate',(.105,.079,.067),.52,.3)
def finish(o,m,par=None,r=0):
 o.data.materials.append(m);o.parent=par
 if r:
  mod=o.modifiers.new('soft edge','BEVEL');mod.width=r;mod.segments=3
 return o
def box(x,y,z,w,h,t,m,par=None,r=.01):
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=b.context.object;o.dimensions=(w,h,t);b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return finish(o,m,par,r)
def turn(profile,m,parent):
 verts=[];faces=[];n=64
 for i,(r,z) in enumerate(profile):
  for j in range(n):
   a=j*2*pi/n;verts.append((r*cos(a),r*sin(a),z))
   k=i*n+j;l=i*n+(j+1)%n
   if i:faces.append((k-n,l-n,l,k))
 mesh=b.data.meshes.new('lathe');mesh.from_pydata(verts,[],faces)
 o=b.data.objects.new('lathe',mesh);sc.collection.objects.link(o)
 for p in mesh.polygons:p.use_smooth=True
 finish(o,m,parent)
def ball(x,y,z,r,m,par):
 b.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r,location=(x,y,z));o=b.context.object
 for p in o.data.polygons:p.use_smooth=True
 return finish(o,m,par)
def chessman(kind,x,y):
 m=ebony if kind.islower() else ivory
 p=b.data.objects.new(kind,None);sc.collection.objects.link(p);p.location=(x,y,0)
 turn([(0,0),(.32,0),(.355,.03),(.364,.073),(.352,.10),(.32,.12),(.339,.146),(.332,.18),(.27,.235),(.25,.26),(.27,.29),(.24,.32),(0,.32)],m,p)
 for z,r in [(.1,.355),(.267,.262)]:
  turn([(r-.02,z-.014),(r,z-.01),(r+.005,z),(r,z+.01),(r-.02,z+.014)],gold,p)
 if kind=='p':
  turn([(.25,.29),(.15,.42),(.135,.59),(.22,.63),(.19,.69),(0,.69)],m,p);ball(0,0,.846,.214,m,p)
  p.scale=(.86,)*3
 if kind=='r':
  turn([(.245,.30),(.209,.55),(.22,.86),(.315,.945),(.315,1.06),(0,1.06)],m,p)
  turn([(.205,.84),(.242,.85),(.244,.873),(.21,.88)],gold,p)
  for i in range(6):
   a=i*pi/3;box(.25*cos(a),.25*sin(a),1.13,.13,.172,.164,m,p,.016).rotation_euler.z=a
 if kind in ['Q','k']:
  turn([(.25,.29),(.21,.36),(.154,.48),(.12,.71),(.111,.93),(.128,1.045),(.248,1.095),(.249,1.128),(.16,1.162),(.175,1.2),(.245,1.225),(.235,1.265),(.16,1.28),(.215,1.41),(.26,1.49),(.236,1.53),(0,1.53)],m,p)
  turn([(.14,1.15),(.215,1.156),(.21,1.19),(.14,1.2)],gold,p)
  if kind=='k':
   ball(0,0,1.517,.131,m,p);box(0,0,1.774,.084,.084,.385,gold,p);box(0,0,1.815,.299,.084,.085,gold,p)
  else:
   for j in range(10):
    a=j*pi/5;ball(.239*cos(a),.239*sin(a),1.547,.04,gold,p)
   ball(0,0,1.57,.136,m,p);ball(0,0,1.72,.048,gold,p)
 return p
for x in range(-5,5):
 for y in range(-4,6):box(x,y,-.087,.996,.996,.17,stone if (x+y)%2==0 else ebony)
king=chessman('k',0,0);rook=chessman('r',-3,0);q=chessman('Q',-6,-4)
chessman('p',0,-1);chessman('p',-1,-1)
def aim(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def soft(x,y,z,w,h,power,color):
 b.ops.object.light_add(type='AREA',location=(x,y,z));o=b.context.object;o.data.energy=power;o.data.shape='RECTANGLE';o.data.size=w;o.data.size_y=h;o.data.color=color;aim(o,(-1,0,1))
soft(1.5,1,2.8,.4,5,255,(1,.035,.012));soft(-3,1.6,3,4,.45,320,(1,.48,.18));soft(-4,-3,2,.53,5,140,(1,.8,.55));soft(3,-2,4,2,3,95,(.43,.6,1))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam
def render(n,eye,target,lens):
 cam.location=eye;aim(cam,target);cam.data.lens=lens;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(Vector(eye)-Vector(target)).length;cam.data.dof.aperture_fstop=1.2
 sc.render.filepath=os.path.abspath('public/'+n+'.jpg');b.ops.render.render(write_still=True)
if 'track' not in sys.argv: render('king',(1.25,-2.85,1.78),(0,0,1.09),38)
if 'track' not in sys.argv: render('rook',(-4.3,-2.25,1.28),(-3,0,.68),40)
q.location=(-1,0,0)
if 'track' not in sys.argv: render('gift',(-1.88,-2.57,2),(-.85,0,1.1),36)
q.location.z=-8;rook.location.x=-1
if 'track' not in sys.argv: render('sealed',(-.8,-1.9,3.9),(-.5,-.33,.68),43)
if 'track' not in sys.argv: render('end',(1.88,-.73,1.06),(0,0,1.31),37)
# A tracking shot as the rook takes the queen
sc.cycles.samples=4;sc.render.resolution_percentage=65
for i in range(30):
 u=i/29;v=min(1,max(0,(u-.08)/.76));v=v*v*(3-2*v)
 rook.location.x=-3+2*v
 q.location=(-1+.75*max(0,(v-.65)/.35),0,0 if v<.93 else -8)
 q.rotation_euler.y=1.6*max(0,(v-.65)/.35)
 render('take%02d'%i,(-2.5+u*1.9,2.51,1.85-.48*u),(-2.22+1.56*u,0,.81),31+6*u)
