"""Render tutorial source passes with Blender 5.3. Only scene copies in memory change."""
from pathlib import Path
import sys, bpy, json, math, numpy as np
from mathutils import Vector
base=Path(__file__).resolve().parents[1]
dest=base/'editing'; dest.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def open_v2():
    global c,s,r,h,m
    bpy.ops.wm.open_mainfile(filepath=str(base/'blender/V2.blend'))
    c=bpy.context;s=c.scene;r=s.render;h=c.view_layer.objects.active;m=h.modifiers[0]
    s.eevee.taa_render_samples=14;s.eevee.use_shadows=False
def adjust(i,v):
    getattr(m.properties.inputs,f'Socket_{i}').value=v;h.update_tag();c.view_layer.update()
def render(tag,p=62,length=180):
    r.resolution_percentage=p;r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
    r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='CUSTOM';r.ffmpeg.custom_constant_rate_factor=15
    r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.gopsize=15;r.ffmpeg.audio_codec='NONE';r.ffmpeg.use_autosplit=False
    r.filepath=str(dest/(tag+'.mp4'));s.frame_start=1;s.frame_end=length;s.frame_set(1)
    print('RENDER',tag,flush=True);bpy.ops.render.render(animation=True)
def info():
    frames=[]
    ls=sorted((o for o in s.objects if o.type=='LIGHT'),key=lambda o:o.name)
    for f in range(1,181):
        s.frame_set(f)
        frames.append(dict(camera=list(s.camera.matrix_world.translation),lights=[dict(pos=list(o.location),color=list(o.data.color),power=o.data.energy) for o in ls]))
    def tree(t):
        return [dict(name=a.name,label=a.label or a.name,type=a.type,position=list(a.location),links=[[i.from_node.name,i.from_socket.name,i.to_socket.name] for b in a.inputs for i in b.links]) for a in t.nodes]
    obj=dict(frames=frames,lights=[o.name for o in ls],geo=tree(m.node_group),mat=tree(h.active_material.node_tree))
    (dest/'scene.json').write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def animate_lights():
    active=[0,0,1,0,2,2,1,3]
    times=[0,193,350,463]
    for i,o in enumerate(sorted((o for o in s.objects if o.type=='LIGHT'),key=lambda a:a.name)):
        j=active[i];d=o.data
        if not j:continue
        for prop in ['diffuse_factor','specular_factor']:
            x=getattr(d,prop)
            for f,v in [(1,0),(times[j],0),(times[j]+18,x),(720,x)]:
                setattr(d,prop,v);d.keyframe_insert(prop,frame=f)
def deformed():
    with bpy.data.libraries.load(str(base/'blender/V1.blend'),link=False) as (src,dst):
        dst.meshes=[next(a for a in src.meshes if '浮雕' in a)]
    for name,typ,n in [('Relief UV','vector',3),('Edge lock','value',1)]:
        b=np.empty(len(h.data.vertices)*n,'f');dst.meshes[0].attributes[name].data.foreach_get(typ,b)
        h.data.attributes[name].data.foreach_set(typ,b)
    node=next(n for n in m.node_group.nodes if getattr(n,'operation','')=='MULTIPLY_ADD')
    node.inputs[1].default_value=1.;node.inputs[2].default_value=0.
    adjust(4,47)
def depth():
    # Animate an orthographic inspection camera around the evaluated vertex mesh.
    for o in s.objects:
        if o.type=='MESH' and o!=h:o.hide_render=True
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.09,.037,.065,1)
    cam=s.camera; cam.animation_data_clear();cam.data.animation_data_clear();cam.parent=None
    cam.data.type='ORTHO';cam.data.ortho_scale=8.7
    for f in list(range(1,181,4))+[180]:
        ang=math.radians(12.+56.*(.5-.5*math.cos(math.pi*2*(f-1)/180)))
        cam.location=Vector((12*math.sin(ang),-12*math.cos(ang)-.33,1.3))
        cam.rotation_euler=(Vector((0,-.33,0))-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
    for f,v in [(1,0.),(12,0.),(74,1.08),(180,1.08)]:
        adjust(3,v);h.keyframe_insert(data_path=m.properties.inputs.Socket_3.path_from_id('value'),frame=f)
    nt=h.active_material.node_tree
    b=next(nd for nd in nt.nodes if nd.type=='BSDF_PRINCIPLED')
    # Tracing grid in native print UV on the true surface, independent of topology density.
    uv=next(nd for nd in nt.nodes if nd.type=='UVMAP')
    sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(uv.outputs[0],sep.inputs[0])
    fs=[]
    for u,mul in enumerate((48,68)):
        prev=sep.outputs[u]
        for op,param in [('MULTIPLY',mul),('FRACT',0),('LESS_THAN',.038)]:
            nd=nt.nodes.new('ShaderNodeMath');nd.operation=op;nd.inputs[1].default_value=param;nt.links.new(prev,nd.inputs[0]);prev=nd.outputs[0]
        fs.append(prev)
    grid=nt.nodes.new('ShaderNodeMath');grid.operation='MAXIMUM'
    for i in range(2):nt.links.new(fs[i],grid.inputs[i])
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.021,.034,.069,1.);mix.inputs[2].default_value=(.93,.54,.21,1)
    nt.links.new(grid.outputs[0],mix.inputs[0])
    for key in ['Base Color','Emission Color']:nt.links.new(mix.outputs[0],b.inputs[key])
    b.inputs['Emission Strength'].default_value=.66
    nt.links.remove(b.inputs['Normal'].links[0])
for tag in args or ['scene','clay','plain','flat','gloss','before','lights','depth']:
    open_v2()
    if tag=='scene':info();continue
    if tag in ('clay','plain'):
        adjust(7,1.0)
        for light in [o for o in s.objects if o.type=='LIGHT']:
            if not light.name.startswith('01'):light.hide_render=True
            else:
                light.data.animation_data_clear();light.data.energy=545
                light.data.color=(.98,.83,.71)

        if tag=='plain':adjust(6,0.)
    if tag in ('flat','gloss'):
        adjust(11,1.);s.view_settings.exposure=1.98
        if tag=='flat':adjust(9,0.)
    if tag=='before':deformed()
    if tag=='lights':animate_lights()
    if tag=='depth':depth()
    render(tag,85 if tag in ('before','gloss','flat') else 60,720 if tag=='lights' else 180)
