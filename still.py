import bpy as b, math, random, os, sys
from math import sin,cos,pi
from mathutils import Vector
import numpy as np
from PIL import Image,ImageFilter
name=sys.argv[1]
random.seed(16)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=True
s.cycles.max_bounces=4
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=b.data.worlds.new('space');s.world.color=(.001,.001,.003)
b.ops.object.camera_add(location=(0,0,15))
cam=s.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=10
def mat(col,rough=.4,emit=0):
 m=b.data.materials.new('surface');m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*col,1)
 p.inputs['Roughness'].default_value=rough
 if emit:p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=emit
 return m
def ball(pos,scale,m,seg=40):
 b.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,location=pos)
 o=b.context.object;o.scale=scale;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def light(pos,power,size,col):
 b.ops.object.light_add(type='AREA',location=pos)
 o=b.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=col
 o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
def stroke(pts,m,r):
 c=b.data.curves.new('line','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4
 a=c.splines.new('BEZIER');a.bezier_points.add(len(pts)-1)
 for v,p in zip(a.bezier_points,pts):v.co=p;v.handle_left_type=v.handle_right_type='AUTO'
 o=b.data.objects.new('curve',c);s.collection.objects.link(o);c.materials.append(m)
def plane(path,z,w,h,energy=1):
 m=mat((0,0,0));n=m.node_tree.nodes;l=m.node_tree.links
 t=n.new('ShaderNodeTexImage');t.image=b.data.images.load(os.path.abspath(path))
 em=n.new('ShaderNodeEmission');em.inputs[1].default_value=energy;l.new(t.outputs[0],em.inputs[0]);l.new(em.outputs[0],n.get('Material Output').inputs[0])
 b.ops.mesh.primitive_plane_add(location=(0,0,z));o=b.context.object;o.scale=(w/2,h/2,1);o.data.materials.append(m)
def stars(count,z):
 m=mat((.65,.78,1),emit=3)
 verts=[];faces=[]
 for i in range(count):
  x=random.uniform(-3,3);y=random.uniform(-5,5);r=.0015+.013*random.random()**9
  j=len(verts);verts.extend((x+r*cos(a*pi/3),y+r*sin(a*pi/3),z+random.uniform(0,.0001)) for a in range(6));faces.append(tuple(range(j,j+6)))
 mesh=b.data.meshes.new('stars');mesh.from_pydata(verts,[],faces);o=b.data.objects.new('stars',mesh);s.collection.objects.link(o);mesh.materials.append(m)
if name=='cell':
 s.world.color=(.21,.095,.051)
 gold=mat((.92,.66,.19),.24);rim=mat((.55,.29,.07));white=mat((1,.95,.8),.25);dark=mat((.04,.015,.006));shine=mat((1,.97,.8),emit=2)
 skin=mat((.63,.32,.21));core=mat((.19,.052,.054))
 for j in range(-4,5):
  for i in range(-2,3):
   x=1.84*i+.86*(j%2);y=j*1.72;z=-3+random.random()*.4
   o=ball((x,y,z),(1.05,1.34,.59),skin);o.rotation_euler.z=random.uniform(-.6,.6)
   ball((x,y,z+.45),(.4,.51,.27),core)
 def edge(t):return 1+.043*sin(3*t+.5)+.028*cos(5*t)
 body=ball((0,.48,0),(1.31,1.24,.79),gold,128)
 for v in body.data.vertices:
  x,y,z=v.co;q=1+(edge(math.atan2(y,x))-1)*(1-z*z);v.co.x*=q;v.co.y*=q
 for i in range(30):
  a=i*pi/15;q=edge(a)
  o=ball((1.36*q*cos(a),.48+1.29*q*sin(a),0),(.049,.135,.048),gold,16);o.rotation_euler.z=a-pi/2
 for x in [-.34,.34]:
  ball((x,.87,.738),(.192,.231,.099),white)
  ball((x,.9,.827),(.098,.135,.041),dark)
  ball((x-.023,.954,.867),(.033,.039,.017),shine,20)
  stroke([(x-.177,1.012,.829),(x,1.04,.856),(x+.166,1.011,.827)],dark,.019)
 stroke([(-.22,.505,.797),(-.012,.484,.805),(.19,.499,.798)],dark,.022)
 for j in range(3):
  x=.5+j*.201
  stroke([(x,.21,.76),(x+.17,1.06,.73),(x+.38,2.38,.55)],shine,.028)
 for i in range(14):
  a=i*.221
  ball((.51+.485*cos(a),-.125+.32*sin(a),.695),(.089,.081,.082),dark if i%2 else rim,20)
 light((-3,5,4),720,4,(1,.91,.72));light((3,-1,3),260,3,(1,.84,.59));light((-3,1,-1),390,2,(1,.52,.21))
 cam.data.dof.use_dof=True;cam.data.dof.focus_distance=14.32;cam.data.dof.aperture_fstop=.20
elif name=='earth':
 stars(460,-5)
 m=mat((1,1,1),.68);n=m.node_tree.nodes;l=m.node_tree.links
 p=n.get('Principled BSDF');p.inputs['Specular IOR Level'].default_value=.11
 def tex(file):
  t=n.new('ShaderNodeTexImage');t.image=b.data.images.load(os.path.abspath(file));return t
 t=tex('earth.jpg');l.new(t.outputs[0],p.inputs['Base Color'])
 o=ball((0,0,0),(2.42,)*3,m,192);o.rotation_euler=(0,0,0)
 def iran(obj):
  mesh=obj.data;uv=mesh.uv_layers.active.data;lat=math.radians(32.4)
  for face in mesh.polygons:
   coords=[]
   for idx in face.loop_indices:
    x,y,z=mesh.vertices[mesh.loops[idx].vertex_index].co.normalized()
    lon=math.atan2(x,z*cos(lat)-y*sin(lat))
    coords.append((idx,(.5+53.7/360+lon/(2*pi))%1,.5+math.asin(max(-1,min(1,y*cos(lat)+z*sin(lat))))/pi))
   wrap=max(i[1] for i in coords)-min(i[1] for i in coords)>.5
   for idx,u,v in coords:uv[idx].uv=(u+int(wrap and u<.5),v)
 iran(o)
 cl=mat((1,1,1));cn=cl.node_tree.nodes;lk=cl.node_tree.links
 ct=cn.new('ShaderNodeTexImage');ct.image=b.data.images.load(os.path.abspath('clouds.png'));lk.new(ct.outputs[0],cn.get('Principled BSDF').inputs['Alpha'])
 cloud=ball((0,0,0),(2.444,)*3,cl,192);iran(cloud)
 atm=mat((0,0,0));n=atm.node_tree.nodes;l=atm.node_tree.links
 f=n.new('ShaderNodeLayerWeight');a=n.new('ShaderNodeMath');a.operation='POWER';a.inputs[1].default_value=4
 l.new(f.outputs['Facing'],a.inputs[0]);mix=n.new('ShaderNodeMixShader');l.new(a.outputs[0],mix.inputs[0])
 em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(.24,.52,1,1);em.inputs[1].default_value=1.6
 l.new(n.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1]);l.new(em.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n.get('Material Output').inputs[0])
 ball((0,0,0),(2.47,)*3,atm,192)
 light((-5,3,5),1160,3,(1,.98,.91));light((4,-1,-5),630,3,(.29,.5,1))
else:
 rng=np.random.default_rng(59)
 y,x=np.mgrid[-960:960,-540:540].astype('f')/192
 u=(x*.89+y*.456)*1.44;v=y*.89-x*.456
 d=np.hypot(u,v);a=np.arctan2(v,u)
 noise=np.zeros_like(d)
 for k in [6,12,24,48,96,192,384,720]:
  noise+=np.asarray(Image.fromarray(rng.normal(size=(k,k)).astype('f')).resize((1080,1920),Image.Resampling.BICUBIC))*.29
 arms=np.exp((np.cos(a*2-4.8*np.log(d+.55)+.34*noise+1)-1)*5)
 disk=np.exp(-d*.49)
 dust=np.exp(noise*.54)
 core=np.exp(-(d/1.26)**1.68)
 rgb=np.zeros((1920,1080,3),'f')
 for w,col in [(disk*dust,[112,5,196]),(arms*disk*dust,[130,376,468]),(core,[250,67,13]),(np.exp(-d*d*2),[125,148,44])]:
  rgb+=w[...,None]*np.array(col)
 rgb+=rng.normal(2,2,rgb.shape)
 Image.fromarray(np.uint8(np.clip(rgb,0,255))).save('disk.png')
 plane('disk.png',-3,5.625,10,1.55)
 stars(1600,-1)
 verts=[];faces=[]
 for i in range(25500):
  rad=random.uniform(.26,5.1);theta=2.4*math.log(rad+.55)-.5+pi*(i%2)+random.gauss(0,.15)
  u=rad*cos(theta)/1.44;v=rad*sin(theta)
  x=.89*u-.456*v;y=-.456*u-.89*v;z=-1+v*.45+random.gauss(0,.11)
  size=.001+random.random()**7*.009
  j=len(verts);verts.extend([(x-size,y-size,z),(x+size,y-size,z),(x,y+size,z)]);faces.append((j,j+1,j+2))
 me=b.data.meshes.new('spiral');me.from_pydata(verts,[],faces);ob=b.data.objects.new('spiral',me);s.collection.objects.link(ob);me.materials.append(mat((.55,.76,1),emit=2))
s.use_nodes=True
n=s.node_tree.nodes;l=s.node_tree.links
g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='HIGH';g.threshold=1.25;g.size=7;g.mix=-.68
l.new(n.get('Render Layers').outputs['Image'],g.inputs[0]);l.new(g.outputs[0],n.get('Composite').inputs[0])
s.render.image_settings.file_format='PNG';s.render.filepath=os.path.abspath(name+'.png')
b.ops.render.render(write_still=True)
im=Image.open(name+'.png').convert('RGB');im.resize((450,800),Image.Resampling.LANCZOS).save(name+'.jpg',quality=93)

