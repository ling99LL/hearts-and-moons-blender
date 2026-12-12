import bpy, numpy as np, math,time,sys,os,gc,warnings
from math import pi,sin,cos,radians,sqrt
from pathlib import Path
from mathutils import Vector,Euler
warnings.filterwarnings('ignore', category=DeprecationWarning)
wd=Path(__file__).resolve().parent
project=wd.parents[1]
root=project/'assets'
outdir=project/'rebuild'
template=project/'blender/shaders.blend'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
stamp=time.time()
def run(file):exec(compile((wd/file).read_text(encoding='utf8'),file,'exec'),globals())
def log(*v):print('%7.2f'%(time.time()-stamp),*v,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
ctx=bpy.context;S=ctx.scene;r=S.render
S.name='红心与月相  ·  立体绘卡'
def collect(name,color,par=None):
    c=bpy.data.collections.new(name);(par or S.collection).children.link(c);c.color_tag=color;return c
def obj(name,data,coll):
    a=bpy.data.objects.new(name,data);coll.objects.link(a);return a
def vec(x,y,z):return (x,-z,y)
def img(pat,name,raw):
    f=next(root.glob(pat))
    im=bpy.data.images.load(str(f),check_existing=False)
    im.name=name
    im.colorspace_settings.name='Non-Color' if raw else 'sRGB'
    im.pack()
    return im
def px(im,channels=3):
    w,h=im.size;b=np.empty(w*h*4,'f');im.pixels.foreach_get(b)
    if channels==1:return np.round(b.reshape(h,w,4)[::-1,:,0]*255).astype('uint8')
    return b.reshape(h,w,4)[::-1,:,:channels].copy()
def node(nt,kind,name,x,y,w=160):
    a=nt.nodes.new(kind);a.label=a.name=name;a.location=(x,y);a.width=w;return a
def ln(t,a,i,b,j):
    t.links.new(a.outputs[i],b.inputs[j]);return b
def one(t,ty,func=lambda o:True):
    l=[a for a in t.nodes if a.type==ty and func(a)]
    assert len(l)==1, (ty,[z.name for z in l])
    return l[0]
def material(title):
    m=bpy.data.materials.new(title)
    if not m.use_nodes:m.use_nodes=True
    m.node_tree.nodes.clear()
    return m,m.node_tree
def attr(t,key,label,x,y):
    a=node(t,'ShaderNodeAttribute',label,x,y,182);a.attribute_name=key;return a
def mix(t,ty,name,x,y,fac=1):
    m=node(t,'ShaderNodeMixRGB',name,x,y);m.blend_type=ty;m.inputs[0].default_value=fac;return m
def tex(t,im,name,x,y,wide=206):
    a=node(t,'ShaderNodeTexImage',name,x,y,wide);a.image=im;a.extension='EXTEND';a.interpolation='Linear';return a
def matte(t,name,x,y,op):
    a=node(t,'ShaderNodeMath',name,x,y);a.operation=op;return a
def linear(rgb):
    a=np.asarray(rgb,dtype='f')/255.
    return tuple(np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).tolist())+(1.,)
# Load the project-local library of editable nodes.
with bpy.data.libraries.load(str(template),link=False) as (src,dst):
    dst.materials=[next(n for n in src.materials if n.startswith('01'))]
    dst.node_groups=[next(n for n in src.node_groups if '深度与表面' in n)]
mat=dst.materials[0];geo=dst.node_groups[0]

art=img('original/152729589.jpg','01  原画   ·   152729589',False)
depth=img('maps/depth.jpg','02  深度   ·   白近黑远',True)
nrm=img('maps/normal.jpg','03  法线   ·   OpenGL',True)
rough=img('maps/roughness.jpg','04  粗糙度   ·   暗亮明哑',True)
W,H=art.size;unit=150.;uw=W/unit;uh=H/unit
print('art',art.size[:],depth.size[:],nrm.size[:],rough.size[:])
work=collect('01   /   浮雕与画面','COLOR_01')
body=collect('02   /   牌面与金边','COLOR_03')
lights=collect('03   /   灯光','COLOR_04')
specs=collect('04   /   宝石反光灯','COLOR_02')
cams=collect('05   /   运镜','COLOR_05')
studio=collect('06   /   背景','COLOR_08')
run('relief.py')
run('surface.py')
run('backing.py')
run('shoot.py')
run('save.py')
