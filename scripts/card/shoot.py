r.resolution_x=1200;r.resolution_y=1600;r.resolution_percentage=100;r.fps=30;r.fps_base=1.
r.pixel_aspect_x=1;r.pixel_aspect_y=1
r.film_transparent=False;r.engine='BLENDER_EEVEE'
S.view_settings.view_transform='Khronos PBR Neutral'
S.view_settings.look='None';S.view_settings.exposure=.16
S.eevee.taa_samples=12;S.eevee.taa_render_samples=32
S.eevee.use_shadows=False;S.eevee.use_raytracing=False;S.eevee.use_fast_gi=False
r.filter_size=1.23
S.frame_start=1;S.frame_end=180;S.sync_mode='FRAME_DROP'
S.world=bpy.data.worlds.new('长夜   ·   暗紫环境')
S.world.color=(.035,.028,.047);S.world.use_nodes=True
bw=one(S.world.node_tree,'BACKGROUND')
bw.inputs[0].default_value=(.047,.049,.075,1);bw.inputs[1].default_value=.25
pivot=obj('摇臂   ·   视差',None,cams);pivot.empty_display_type='PLAIN_AXES';pivot.empty_display_size=.25
cd=bpy.data.cameras.new('正交   ·   红心与月相')
camera=obj('镜头   ·   六秒循环',cd,cams)
camera.parent=pivot;camera.location=(0,0,12)
cd.type='ORTHO';cd.sensor_fit='VERTICAL';cd.clip_start=.1;cd.clip_end=70;cd.display_size=.5;cd.passepartout_alpha=1
S.camera=camera
def area(name,color,w,h,target,reflect=False):
    d=bpy.data.lights.new(name,'AREA');o=obj(name,d,specs if reflect else lights)
    d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=color;d.use_shadow=False
    if reflect:
        d.diffuse_factor=0;d.volume_factor=0;d.transmission_factor=0
    return (o,Vector(vec(*target)))
def setkey(l,f,x,y,z,e):
    o,t=l;o.location=vec(x,y,z)
    o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler('XYZ',o.rotation_euler)
    o.data.energy=e
    o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f);o.data.keyframe_insert('energy',frame=f)
key=area('01   晨金   ·   主光',(1.,.756,.551),3.4,3.7,(0,1.,.5))
fill=area('02   月蓝   ·   补光',(.505,.675,1.),3.6,5.46,(0,.3,.5))
ruby=area('03   胭脂   ·   轮廓',(1.,.243,.354),1.6,4.,(0,.0,.3))
foot=area('04   月相   ·   冷白',(.774,.79,1),3.7,1.5,(0,-2.62,.4))
softbox=area('05   冠冕   ·   条形柔光',(1.,.856,.674),.56,3.4,(0,1.12,.55),True)
glint=area('06   宝石   ·   高光',(.72,.806,1.),1.74,.34,(.5,.6,.4),True)
def animate(f):
    p=2*pi*(f-1)/180
    push=(1-cos(p))/2
    yaw=radians(7.3*sin(p))
    pitch=radians(2.75*sin(2*p)+1.08*sin(p))
    roll=radians(-1.36*sin(p)+.40*sin(2*p))
    pivot.location=vec(.014*sin(p),.020*sin(2*p),.18)
    pivot.rotation_euler=(pi/2+pitch,0,yaw);camera.rotation_euler=(0,0,roll)
    pivot.keyframe_insert('location',frame=f);pivot.keyframe_insert('rotation_euler',frame=f)
    camera.keyframe_insert('rotation_euler',frame=f)
    cd.ortho_scale=uh*(1.125-.056*push)
    cd.keyframe_insert('ortho_scale',frame=f)
    u=sin(p-1.08);v=cos(p-1.08)
    setkey(key,f,5.12*u,3.20+1.92*v,5.21-.50*u*u,230+100*u*u+18*v)
    setkey(fill,f,-5.07*u,.61-2.66*v,5.36-.9*u*u,147+80*u*u-23*v)
    setkey(ruby,f,5.3*cos(p-.46),.96+2.6*sin(p-.46),1.94,43+35*cos(p-.46)**2)
    setkey(foot,f,2.45*cos(p),-4.89,3.94,116+22*sin(p))
    setkey(softbox,f,5.88*sin(p-.43),2.41+1.72*cos(p-.43),4.8,172)
    setkey(glint,f,3.69*cos(p+.10),.5+4.27*sin(p+.10),4.2,102)
for f in range(1,182,10):animate(f)
for a in bpy.data.actions:
    for layer in a.layers:
        for st in layer.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    fc.modifiers.new('CYCLES');fc.update()
for name,f in [('正面',1),('右移',46),('推近',91),('左移',136)]:S.timeline_markers.new(name,frame=f)
S.frame_set(1);ctx.view_layer.update()
log('lights ready')
