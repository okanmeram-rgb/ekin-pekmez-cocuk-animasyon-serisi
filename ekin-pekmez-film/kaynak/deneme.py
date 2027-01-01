import sys,time; from chars import *
t0=time.time(); which=sys.argv[1]; out=sys.argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; materials(); new_coll('x')
g=mat('zemin',srgb(214,200,182),.9); box('z',(6,6,.02),g,(0,0,-.01)); box('w',(6,.02,4),mat('duvar',srgb(200,212,210),.9),(0,1.6,1.5))
K=E=S=None
if 'e' in which: E=Ekin(); E.pose(Ekin.PRONE,xform((-.19 if 'p' in which else 0,0,0),.12),head=(.05,.05,.10),gaze=(0,0),smile=1,op=.62,squint=.3)
if 'p' in which: K=Pekmez(); K.pose(Pekmez.LOAF if 'e' in which else Pekmez.SIT,xform((.22 if 'e' in which else 0,0,0),-.15),head=(.1,.05,-.06),gaze=(0,.05),smile=.5)
if 's' in which: S=Star(); S.pose((.03,-.02,.50),glow=1,smile=.8); S.particles(np.random.default_rng(1).normal(size=(30,3))*.12+V3(.02,-.1,.5),np.full(30,.003))
def light(t,loc,rot,e,size,c=(1,1,1)):
    L=bpy.data.lights.new('l',t);L.energy=e;L.color=c
    if t=='AREA':L.size=size
    o=link(bpy.data.objects.new('l',L));o.location=loc;o.rotation_euler=rot
light('AREA',(-1.5,-1.6,1.8),(.85,0,-.75),38,1.4,(1,.9,.78)); light('AREA',(1.8,.9,1.4),(-.9,.9,0),22,1,(.8,.88,1))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.95,1);w.node_tree.nodes['Background'].inputs[1].default_value=.45
c=bpy.data.cameras.new('c');o=link(bpy.data.objects.new('c',c));sc.camera=o;c.lens=float(sys.argv[3]);a=float(sys.argv[4]);z=float(sys.argv[5]);d=1.6
o.location=(d*math.sin(a),-d*math.cos(a),z+.12);o.rotation_euler=(Vector((0,0,z))-o.location).to_track_quat('-Z','Y').to_euler()
R=sc.render;R.engine='CYCLES';R.resolution_x=800;R.resolution_y=600;R.filepath=out;C=sc.cycles;C.samples=12;C.use_denoising=True;C.max_bounces=3
sc.view_settings.view_transform='AgX'; 
try: sc.view_settings.look='AgX - Medium High Contrast'
except Exception as e: print(e)
t1=time.time();bpy.ops.render.render(write_still=True);print('kur',round(t1-t0,1),'render',round(time.time()-t1,1))
