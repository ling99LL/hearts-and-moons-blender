# Retain the supplied live depth texture. Stabilize the depth sampling on rigid details.
md=hero.modifiers[0];geo=md.node_group;me=hero.data
s4=next(s for s in geo.interface.items_tree if s.identifier=='Socket_4')
print('base max',s4.max_value)
s4.max_value=max(510,s4.max_value);s4.default_value=195
md.properties.inputs.Socket_4.value=195
def arr(key,prop,channels):
    v=np.empty(len(me.vertices)*channels,'f')
    if key is None:me.vertices.foreach_get(prop,v)
    else:me.attributes[key].data.foreach_get(prop,v)
    return v.reshape(-1,channels) if channels>1 else v
xyz=arr(None,'co',3)
x=xyz[:,0]*150.+424.5;y=600.-xyz[:,1]*150.
uv=arr('Relief UV','vector',3)
for i,(u,v,rad) in enumerate([(143.5,914.,35.),(197.2,998.,36.),(299.8,1077.2,37.),(433.9,1113.7,37.),(568.7,1077.,37.),(669.7,998.,37.),(725.4,913.7,35.)]):
    ok=((x-u)**2+(y-v)**2)<rad**2
    uv[ok,0]=(u+(x[ok]-u)*.33)/849.
    uv[ok,1]=1.-(v+(y[ok]-v)*.33)/1200.
# The small printed card is planar. Give its depth sample extra margin, away from the far red heart.
def sdf(x,y,poly):
    d=np.full_like(x,-1.e3)
    for (a,b),(c,e) in zip(poly,poly[1:]+poly[:1]):
        d=np.maximum(d,((e-b)*(x-a)-(c-a)*(y-b))/math.hypot(e-b,c-a))
    return d
import math
pc=[(598.8,337.5),(636.2,374.1),(611.,469.8),(569.,432.)]
m=sdf(x,y,pc)
ok=m<17.
uv[ok,0]=(603.+(x[ok]-603.)*.21)/849.
uv[ok,1]=1-(404.+(y[ok]-404.)*.26)/1200.
me.attributes['Relief UV'].data.foreach_set('vector',uv.ravel())
k=np.clip((np.minimum(x,849.-x)-.45)/84.,0,1);k=k*k*(3-2*k)
me.attributes['Edge lock'].data.foreach_set('value',k)
me.update()
center=next(n for n in geo.nodes if getattr(n,'operation','')=='SUBTRACT')
height=next(n for n in geo.nodes if n.name.startswith('04   高度'))
# Separate the relief from the patterned mounting and reduce abrupt depth steps within the figure.
for n in geo.nodes:
    if n.location.x<=center.location.x+1:n.location.x-=239
lift=geo.nodes.new('ShaderNodeMath');lift.operation='MULTIPLY_ADD'
lift.name=lift.label='压缩落差  /  抬高底面';lift.location=(-229.,248.);lift.width=189
lift.inputs[1].default_value=.50
lift.inputs[2].default_value=.307
geo.links.new(center.outputs[0],lift.inputs[0]);geo.links.new(lift.outputs[0],height.inputs[0]);lift.select=False
hero.update_tag();ctx.view_layer.update()
print('dimensions',hero.dimensions[:])
