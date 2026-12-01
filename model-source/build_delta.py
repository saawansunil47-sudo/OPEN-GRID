import bpy, math, os
from mathutils import Vector,Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(name,c,metal=0,rough=.45):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
white=mat('Ivory rally paint',(.88,.9,.88),.15);black=mat('Graphite trim',(.027,.035,.04));rubber=mat('Tyres',(.018,.022,.024),0,.85);glass=mat('Smoked glazing',(.055,.115,.14),.5,.18);red=mat('Martini red',(.75,.025,.045));navy=mat('Midnight blue',(.018,.045,.09));blue=mat('Sky blue',(.12,.37,.6));metal=mat('Alloy',(.5,.53,.55),.8);lamp=mat('Lamp glass',(.85,.9,.85),.3,.12);amber=mat('Indicators',(.95,.34,.025));tail=mat('Rear lamps',(.6,.018,.01));yellow=mat('Pirelli yellow',(1,.7,.02))
def finish(o,n,m):o.name=n;o.data.materials.append(m);return o
def box(n,loc,dim,m,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);finish(o,n,m)
 if bevel:
  mod=o.modifiers.new('Edges','BEVEL');mod.width=bevel;mod.segments=2;bpy.ops.object.modifier_apply(modifier=mod.name)
 return o
def mesh(n,vs,fs,m):
 d=bpy.data.meshes.new(n);d.from_pydata(vs,[],fs);d.update();o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);return finish(o,n,m)
def poly(n,vs,m):return mesh(n,vs,[tuple(range(len(vs)))],m)
def cyl(n,loc,r,depth,m,axis='X',vertices=32):
 bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=depth,location=loc);o=bpy.context.object
 if axis!='Z':o.rotation_euler[1 if axis=='X' else 0]=math.pi/2
 return finish(o,n,m)
def rod(n,a,b,r,m):
 a,b=Vector(a),Vector(b);o=cyl(n,(a+b)/2,r,(b-a).length,m,'Z',12);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def text(n,body,loc,size,m,side=None):
 bpy.ops.object.text_add(location=loc);o=bpy.context.object;o.name=n;o.data.body=body;o.data.align_x='CENTER';o.data.align_y='CENTER';o.data.size=size;o.data.extrude=.0003;o.data.resolution_u=2
 if side:
  right=Vector((0,side,0));up=Vector((0,0,1));o.rotation_euler=Matrix((right,up,right.cross(up))).transposed().to_euler()
 else:o.rotation_euler=(math.pi/2,0,0)
 o.data.materials.append(m);bpy.ops.object.convert(target='MESH');return bpy.context.object
body=box('Body',(0,0,.67),(1.68,3.96,.67),white,.055)
for y in [-1.23,1.23]:
 cutter=cyl('Arch cutter',(0,y,.36),.43,2.4,black);bpy.context.view_layer.objects.active=body;m=body.modifiers.new('Wheel arch','BOOLEAN');m.object=cutter;m.operation='DIFFERENCE';bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(cutter,do_unlink=True)
vs=[(-.79,-.92,.97),(.79,-.92,.97),(.7,-.4,1.49),(-.7,-.4,1.49),(-.79,1.77,.97),(.79,1.77,.97),(.7,1.38,1.49),(-.7,1.38,1.49)]
mesh('Cabin',vs,[(0,1,2,3),(4,7,6,5),(3,2,6,7),(0,3,7,4),(1,5,6,2)],white)
poly('Windscreen',[(-.69,-.925,1.01),(.69,-.925,1.01),(.635,-.443,1.455),(-.635,-.443,1.455)],glass)
poly('Hatch glass',[(-.65,1.755,1.01),(-.61,1.418,1.45),(.61,1.418,1.45),(.65,1.755,1.01)],glass)
for side in [-1,1]:
 for ya,yb in [(-.84,.49),(.57,1.64)]:poly('Side glass',[(side*.798,ya,1.01),(side*.798,yb,1.01),(side*.711,yb-.10,1.445),(side*.711,max(ya+.34,-.37),1.445)],glass)
 for y in [-1.23,1.23]:
  vs=[]
  for i in range(17):
   a=i*math.pi/16
   for x,r in [(side*.837,.44),(side*.94,.425),(side*.945,.38)]:vs.append((x,y+math.cos(a)*r,.36+math.sin(a)*r))
  fs=[]
  for i in range(16):
   for j in range(2):a=i*3+j;fs.append((a,a+3,a+4,a+1))
  mesh('Flared arch',vs,fs,white)
 for k,m in enumerate([navy,blue,white,navy,red]):
  z0=.81+k*.032;points=[(-1.88,z0),(-.95,z0+.035),(-.45,z0+.10),(.8,z0+.10),(1.35,z0+.17),(1.8,z0+.30)];vs=[]
  for y,z in points:
   h=.1 if m==red else .025;vs.extend([(side*(.846-max(0,z-.97)*.17),y,z),(side*(.847-max(0,z+h-.97)*.17),y,z+h)])
  mesh('Livery stripe',vs,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(points)-1)],m)
 rod('Door seam',(side*.85,.51,.39),(side*.85,.51,1),.006,black)
 for y,z in [(.33,.91),(1.4,.94)]:box('Handle',(side*.858,y,z),(.025,.16,.045),black,.008)
 box('Mirror',(side*.93,-.74,1.055),(.19,.23,.1),black,.025)
 text('Race number','57',(side*.855,.12,.66),.29,black,side)
 box('Rally header',(side*.853,.12,.86),(.008,.48,.065),blue);text('Rally text','RALLY',(side*.86,.12,.86),.044,white,side)
 text('Michelin','MICHELIN',(side*.855,-1.27,.91),.098,black,side)
 cyl('Martini roundel',(side*.854,.91,.69),.15,.004,red);box('Martini label',(side*.862,.91,.69),(.008,.66,.145),navy);text('Martini','MARTINI',(side*.87,.91,.69),.107,white,side)
 box('Pirelli panel',(side*.854,.12,.42),(.006,.4,.09),yellow);text('Pirelli','PIRELLI',(side*.86,.12,.42),.068,red,side)
 for j,label in enumerate(['sparco','brembo','WEBER']):text(label,label,(side*.855,-.42,.69-j*.095),.051,black,side)
 for y,z,h in [(1.66,.26,.42),(-.78,.24,.35)]:box('Mudflap',(side*.83,y,z),(.24,.035,h),red)
for x,m,w in [(-.4,navy,.13),(-.29,blue,.07),(-.21,red,.08),(.4,navy,.13),(.29,blue,.07),(.21,red,.08)]:box('Bonnet stripe',(x,-1.43,1.009),(w,.86,.005),m)
for x in [-.58,.58]:
 for y in [-1.1,-1.18,-1.26]:box('Cooling slot',(x,y,1.016),(.24,.025,.008),black)
box('Front bumper',(0,-2.005,.39),(1.8,.17,.31),white,.025);box('Grille',(0,-2.002,.76),(1.52,.025,.27),black);box('Radiator',(0,-2.1,.4),(1.11,.015,.19),black)
for x in [-.49,-.25,0,.25,.49]:box('Grille slat',(x,-2.113,.4),(.025,.012,.19),white)
for x in [-.7,-.43,.43,.7]:cyl('Headlight bezel',(x,-2.035,.8),.135,.045,black,'Y');cyl('Headlight',(x,-2.065,.8),.107,.012,lamp,'Y')
for x in [-.74,.74]:box('Indicator',(x,-2.1,.48),(.2,.02,.09),amber)
box('Lamp bar',(0,-2.16,.75),(1.25,.06,.045),metal)
for x in [-.48,-.16,.16,.48]:
 cyl('Auxiliary housing',(x,-2.16,1),.154,.12,black,'Y');cyl('Auxiliary lens',(x,-2.235,1),.134,.015,lamp,'Y');rod('Lamp stand',(x,-2.14,.77),(x,-2.14,.91),.016,metal)
text('Windscreen banner','MARTINI RACING',(0,-.487,1.43),.12,white);box('Spoiler',(0,1.46,1.52),(1.55,.27,.065),white,.02);text('Spoiler banner','MARTINI RACING',(0,1.315,1.545),.1,navy)
box('Rear bumper',(0,2,.4),(1.79,.15,.26),white,.025)
for x in [-.62,.62]:box('Rear lamp',(x,1.997,.77),(.31,.025,.18),tail)
cyl('Exhaust',(.57,2.07,.23),.065,.25,metal,'Y')
for side in [-1,1]:
 for y,axle in [(-1.23,'F'),(1.23,'R')]:
  bpy.ops.object.empty_add(location=(side*.87,y,.36));pivot=bpy.context.object;pivot.name='Wheel_'+axle+('L' if side<0 else 'R');parts=[]
  for n,x,r,d,m in [('Tyre',.87,.355,.255,rubber),('Rim',1.002,.276,.025,white),('Disc',1.018,.224,.008,black),('Hub',1.039,.095,.02,white),('Cap',1.054,.037,.012,black)]:parts.append(cyl(n,(side*x,y,.36),r,d,m))
  for i in range(20):
   a=i*math.tau/20;parts.append(rod('Spoke',(side*1.03,y+math.sin(a)*.095,.36+math.cos(a)*.095),(side*1.03,y+math.sin(a+.08)*.255,.36+math.cos(a+.08)*.255),.014,white))
  for i in range(5):
   a=i*math.tau/5;parts.append(cyl('Lug',(side*1.055,y+math.sin(a)*.06,.36+math.cos(a)*.06),.009,.01,metal,vertices=6))
  for o in parts:o.parent=pivot;o.matrix_parent_inverse=pivot.matrix_world.inverted()
for pivot in [o for o in bpy.data.objects if o.type=='EMPTY']:
 bpy.ops.object.select_all(action='DESELECT');parts=list(pivot.children)
 for o in parts:o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();parts[0].name=pivot.name+'_Mesh'
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.context.scene.objects:
 if o.type=='MESH' and not o.parent:o.select_set(True)
bpy.context.view_layer.objects.active=body;bpy.ops.object.join();body.name='Body'
for o in bpy.context.scene.objects:o.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'model-source/lancia-delta-57.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'dist/models/lancia-delta-57.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True)
world=bpy.context.scene.world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.19,.21,1)
box('Floor',(0,0,-.065),(200,200,.1),mat('Studio',(.1,.13,.14),0,.8))
for loc,power,size in [((2,-4,6),1000,5),((-4,-1,3),800,4),((0,5,5),1100,3)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,.7))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(-5,-7,3.3));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,.75))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=6.1
s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=False;s.render.resolution_x=1100;s.render.resolution_y=740;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.render.filepath=os.path.join(ROOT,'dist/models/lancia-delta-57.jpg');bpy.ops.render.render(write_still=True)
