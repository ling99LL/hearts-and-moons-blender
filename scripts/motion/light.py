import math
def extra(name,kind):
    data=bpy.data.lights.new(name,kind)
    obj=put(name,data,key.users_collection[0])
    data.use_shadow=False
    return obj
ice=extra('07   孔雀蓝   ·   侧光','AREA')
beam=extra('08   掠影   ·   斜向扫光','SPOT')
beam.data.use_custom_distance=False
beam.data.spot_size=radians(38.)
beam.data.spot_blend=.976
beam.data.shadow_soft_size=.48;beam.scale=(.57,4.65,1.)
beam.data.specular_factor=.52
alllamps=[key,fill,ruby,foot,softbox,glint,ice,beam]
for l,w,h,s in [(key,3.15,3.65,.83),(fill,4.,4.72,.69),(ruby,1.11,4.8,.70),(foot,3.5,1.13,.76),(softbox,.52,3.98,1.),(glint,2.35,.32,1.),(ice,.93,4.75,.82)]:
    d=l.data;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.specular_factor=s
key.name='01   晨金   ·   绕行主光'
fill.name='02   月蓝   ·   交替补光'
foot.name='04   月相   ·   底光'
for o in alllamps:
    o.data.name=o.name
    o.data.use_shadow=False
    o.rotation_mode='QUATERNION'
    o.data.volume_factor=0
gain={ruby:bounce,ice:bounce,softbox:strip,glint:strip,beam:spotamp}
for o,ctrl in gain.items():
    o['功率曲线']=1.
    o.id_properties_ui('功率曲线').update(min=0.,max=3600.,description='按动画时序变化的基础功率。统一调整请用「00  摆幅与灯光」。')
    drv(o.data,'energy',-1,'power*gain',[('power',o,prop('功率曲线')),('gain',rig,prop(ctrl))])
def rgb(a,b,q):return tuple(float(u+(v-u)*q) for u,v in zip(a,b))
def pulse(p,c,w):return math.exp((math.cos(p-radians(c))-1)/w**2)
def pose(o,f,x,y,z,e,col,aim,twist=0.):
    o.location=vec(x,y,z)
    normal=(vec(*aim)-o.location).normalized()
    # Keep softbox long axes aligned with the printed card, even at the zenith.
    right=normal.cross(Vector((0,0,1))).normalized()
    up=right.cross(normal).normalized()
    q=Matrix((right,up,-normal)).transposed().to_quaternion() @ Quaternion((0,0,1),radians(twist))
    if f>1 and o.rotation_quaternion.dot(q)<0:q.negate()
    o.rotation_quaternion=q;o.data.color=col
    for param in ['location','rotation_quaternion']:o.keyframe_insert(param,frame=f)
    o.data.keyframe_insert('color',frame=f)
    if o in gain:
        o['功率曲线']=float(e);o.keyframe_insert(data_path=prop('功率曲线'),frame=f)
    else:
        o.data.energy=e;o.data.keyframe_insert('energy',frame=f)
def light(f):
    p=2*pi*(f-1)/180
    sx=sin(p);cx=cos(p)
    cool=pulse(p,90,.64)
    dusk=pulse(p,260,.78)
    fire=pulse(p,173,.62)
    rose=pulse(p,277,.55)
    home=pulse(p,351,.72)
    # Alternate dominant sources. Keep a neutral base in face shadows.
    a=sin(p-.9+.26*sin(2*p))
    b=cos(p-.9+.26*sin(2*p))
    warm=rgb((1.,.727,.493),(.405,.672,1.),cool)
    warm=rgb(warm,(1.,.521,.338),fire)
    warm=rgb(warm,(.754,.501,1.),dusk)
    pose(key,f,4.74*a,2.72+1.69*b,4.83-.34*a*a,(212+141*a*a+13*b)*(1-.46*cool-.52*dusk+.09*home),warm,(0.,1.15,.52),-18+27*sx)
    b=cos(p-.68);a=sin(p-.61)
    cfill=rgb((.566,.714,1.),(.284,.78,1.),cool)
    cfill=rgb(cfill,(1.,.513,.762),.50*fire)
    cfill=rgb(cfill,(.443,.55,1.),dusk)
    pose(fill,f,-4.98*a,1.02-2.94*b,5.28-.66*a*a,(102+89*a*a)*(1+1.12*cool+.96*dusk-.48*fire),cfill,(0.,.23,.52),27-32*cx)
    # Grazing red profile and petrol-blue counterlight move along opposite sides.
    pose(ruby,f,4.35+.81*sin(p+.34),.39+2.76*sin(2*p+.24),1.52+.59*cos(2*p-.68),39+133*rose+106*fire+37*home,
         rgb((1.,.068,.124),(1.,.079,.389),dusk),(.98,.15,.46),18*cos(p))
    pose(ice,f,-4.65+.82*cos(p-.21),.43+2.98*cos(2*p-.45),1.85+.63*sin(2*p-.67),26+159*cool+129*dusk,
         rgb((.052,.662,1.),(.144,.228,1.),dusk),(-1.09,.26,.4),-12*sin(p))
    bottom=rgb((.626,.69,1.),(.86,.235,.517),rose)
    bottom=rgb(bottom,(1.,.58,.224),fire)
    pose(foot,f,3.33*sin(2*p+1.03),-5.01+.57*cx,3.31+.36*sin(p),58+74*(.5+.5*cos(2*p-.41))+42*cool,bottom,(0.,-2.42,.36),12*sin(2*p))
    # Two separate sweeps across printed foil and jewels with changing azimuth.
    spec=rgb((1.,.784,.507),(.45,.885,1.),cool)
    spec=rgb(spec,(1.,.525,.934),dusk)
    pose(softbox,f,5.79*sin(p-.56),2.21+2.01*cos(2*p-.07),4.07+.72*cx,175+155*(.5+.5*sin(3*p-.47)),spec,(0.,.86,.48),-23+25*sin(p))
    pose(glint,f,4.22*cos(2*p+.86),.08+4.56*sin(2*p+.86),4.62,118+77*(.5+.5*cos(3*p+.33)),
         rgb((.593,.73,1.),(1.,.72,.488),fire),(.0,.2,.53),-10-31*sin(p-.4))
    x=4.24*sin(p-.56);y=.45+.96*cos(p-.49)
    tint=rgb((1.,.718,.323),(.31,.847,1.),(.5-.5*cx))
    pose(beam,f,x+1.45,y+1.84,4.97,(992+188*sin(2*p-.15))*(1.-.33*pulse(p,219,.28)-.15*pulse(p,33,.27)),tint,(x,y,.43),-28+7*cos(p))
for fr in range(1,182,3):light(fr)
# Preserve the dark contact shadow while the sweep reaches the velvet behind the card.
def named(m,ty):
    return next(a for a in m.nodes if a.type==ty)
vel=next(m for m in bpy.data.materials if '丝绒底色' in m.name)
tree=vel.node_tree
out=named(tree,'OUTPUT_MATERIAL');out.location=(768,320)
emit=named(tree,'EMISSION');emit.inputs['Strength'].default_value=.72
def make(t,kind,name,x,y):
    n=t.nodes.new(kind);n.name=n.label=name;n.location=(x,y);n.select=False;return n
hue=make(tree,'ShaderNodeHueSaturation','丝绒反射色',-9,10);hue.inputs['Saturation'].default_value=.39;hue.inputs['Value'].default_value=.887
diff=make(tree,'ShaderNodeBsdfDiffuse','受光面',212,28);diff.inputs['Roughness'].default_value=.87
add=make(tree,'ShaderNodeAddShader','低光与反射',494,289)
for src,sock,tgt,inpt in [(emit.inputs[0].links[0].from_node,0,hue,'Color'),(hue,0,diff,0),(diff,0,add,1),(emit,0,add,0),(add,0,out,0)]:
    tree.links.new(src.outputs[sock],tgt.inputs[inpt])
ink=next(n.node_tree for n in hero.active_material.node_tree.nodes if '颜料与高光' in n.name)
ink.nodes['冷调暗部'].inputs[2].default_value=(.238,.231,.307,1.)
for fr,txt in [(1,'晨金'),(46,'右摆   /   冰蓝'),(91,'推近   /   赤金'),(136,'左摆   /   玫紫')]:
    S.timeline_markers.new(txt,frame=fr)
if 'noshadow' not in args:
    S.eevee.use_shadows=True
    key.data.use_shadow=True
    fill.data.use_shadow=True
