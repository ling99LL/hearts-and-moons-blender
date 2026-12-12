from pathlib import Path
from math import pi,sin,cos,sqrt,radians,exp,atan,atan2
from mathutils import Vector,Euler,Matrix,Quaternion
import bpy,sys,os,numpy as np
from bpy_extras.object_utils import world_to_camera_view
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
wd=Path(__file__).resolve().parent
source=Path(bpy.data.filepath)
outfolder=source.parent
dest=outfolder/'V2.blend'
def run(name):exec(compile((wd/name).read_text(encoding='utf-8'),name,'exec'),globals())
def vec(x,y,z):return Vector((x,-z,y))
ctx=bpy.context;S=ctx.scene;r=S.render
S.name='红心与月相 V2   ·   流光'
hero=ctx.view_layer.objects.active
assert '浮雕' in hero.name and len([i for i in bpy.data.images if i.packed_file])==4
camera=S.camera;pivot=camera.parent;cd=camera.data
lights=sorted([o for o in S.objects if o.type=='LIGHT'],key=lambda a:a.name)
key,fill,ruby,foot,softbox,glint=lights
for obj in [camera,pivot,cd,*lights,*[a.data for a in lights]]:obj.animation_data_clear()
for action in list(bpy.data.actions):
    if action.users==0:bpy.data.actions.remove(action)
S.timeline_markers.clear()
S.frame_set(1)
def put(name,data,c):
    o=bpy.data.objects.new(name,data);c.objects.link(o);return o
coll=bpy.data.collections.new('00   /   摆幅与灯光控制');coll.color_tag='COLOR_04';S.collection.children.link(coll)
rig=put('00   摆幅与灯光   ·   自定义属性',None,coll)
rig.empty_display_type='CIRCLE';rig.empty_display_size=.49;rig.location=(0,0,-5.0)
rig.rotation_mode='XYZ'
def control(name,val,lo,hi,txt):
    rig[name]=float(val)
    rig.id_properties_ui(name).update(min=float(lo),max=float(hi),default=float(val),description=txt,precision=2)
def drv(data,key,index,expr,params):
    d=(data.driver_add(key,index) if index>=0 else data.driver_add(key)).driver
    d.type='SCRIPTED'
    for name,src,path in params:
        v=d.variables.new();v.name=name;v.type='SINGLE_PROP'
        v.targets[0].id_type='OBJECT';v.targets[0].id=src;v.targets[0].data_path=path
    d.expression=expr
def prop(n):return '["'+n+'"]'
pan='01  左右摆角（度）';tilt='02  俯仰摆角（度）';roll='03  画面倾角（度）'
bounce='04  彩色轮廓光';strip='05  流动高光';spotamp='06  扫光强度'
control(pan,18.,0,21,'水平单侧摆角。第 46 和第 136 帧为两个侧向极值。')
control(tilt,8.,0,10,'镜头上下起伏幅度。')
control(roll,3.65,0,4.3,'画面绕镜头轴的倾角。')
control(bounce,1.,0.,1.6,'调节两侧的红紫和青蓝轮廓光。')
control(strip,1.,0.,1.6,'调节两盏移动柔光箱对金边和宝石的反射。')
control(spotamp,1.,0.,1.6,'调节掠过卡面的暖金与冷蓝聚光。')
def rot(target,axis,ch,label,offset=0.0):
    drv(target,'rotation_euler',axis,str(offset)+'+wave*gain*0.017453292519943295',[('wave',rig,'rotation_euler[%d]'%ch),('gain',rig,prop(label))])
rot(pivot,2,2,pan);rot(pivot,0,0,tilt,pi/2);rot(camera,2,1,roll)
pivot.location=vec(0,0,.26);pivot.rotation_euler[1]=0.
camera.location=(0,0,27);camera.rotation_euler[0]=0;camera.rotation_euler[1]=0
cd.type='PERSP';cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.clip_end=100;cd.clip_start=.1
cd.name='长焦   ·   红心与月相 V2';camera.name='镜头   ·   六秒大幅环绕';pivot.name='摇臂   ·   双轴'
def move(f):
    p=2*pi*(f-1)/180
    sx=sin(p)
    pitch=.74*sin(2*p)+.35*sin(p)
    roll=-.865*sin(p)+.29*sin(2*p)
    rig.rotation_euler=(pitch,roll,sx)
    rig.keyframe_insert('rotation_euler',frame=f,group='轨迹  /  俯仰、倾斜、水平')
    push=(1-cos(p))/2
    cd.lens=27.*36/(8*(1.146-.068*push+.045*sx*sx))
    cd.keyframe_insert('lens',frame=f)
def cycle():
    for a in bpy.data.actions:
        for layer in a.layers:
            for st in layer.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves:
                        if not len(fc.modifiers):fc.modifiers.new('CYCLES')
                        fc.update()
for f in range(1,182,5):move(f)
cycle()
def frameinfo():
    # Exact projecting bounds on all four rounded edges of the physical card.
    rim=next(o for o in S.objects if '圆角牌边' in o.name)
    verts=[rim.matrix_world @ v.co for v in rim.data.vertices[9*76:10*76]]
    data=[]
    for f in range(1,182,3):
        S.frame_set(f)
        m=camera.calc_matrix_camera(ctx.evaluated_depsgraph_get(),x=r.resolution_x,y=r.resolution_y) @ camera.matrix_world.inverted()
        v=np.array([m @ p.to_4d() for p in verts])
        u=v[:,:2]/v[:,3:4]
        left,right,top,bottom=(1+u[:,0].min())*600,(1-u[:,0].max())*600,(1-u[:,1].max())*800,(1+u[:,1].min())*800
        a=(f,*[round(x) for x in (left,right,top,bottom)],round(180*pivot.rotation_euler[2]/pi,2),round(180*pivot.rotation_euler[0]/pi-90.,2),round(180*camera.rotation_euler[2]/pi,2))
        data.append(a)
        if (f-1)%15==0:print(*a)
    for i in range(1,5):print('tight',i,min(data,key=lambda d:d[i]))
    print('drivers',[(o.name,[(d.driver.is_valid,d.driver.is_simple_expression) for d in o.animation_data.drivers]) for o in (pivot,camera)])
    S.frame_set(1)
if 'bounds' in args:frameinfo()
run('support.py')
run('light.py')
cycle()
run('package.py')
