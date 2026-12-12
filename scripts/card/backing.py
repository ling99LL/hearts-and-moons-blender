# Geometry for the engraved playing-card mount. Coordinates used here are in source pixels.
def drive(s,idx):
    dr=s.driver_add('default_value').driver;dr.type='AVERAGE'
    v=dr.variables.new();v.name='channel';v.type='SINGLE_PROP';tgt=v.targets[0]
    tgt.id_type='OBJECT';tgt.id=hero
    tgt.data_path=getattr(mod.properties.inputs,'Socket_'+str(idx)).path_from_id('value')
def inkmat(name,panel=False):
    m,t=material(name)
    m.diffuse_color=linear((130,46,54)) if panel else linear((248,245,234))
    uv=node(t,'ShaderNodeUVMap','纸面坐标',-1240,215);uv.uv_map='Print UV'
    original=tex(t,art,'印刷色',-1001,457)
    ln(t,uv,0,original,0)
    if panel:
        blended=original
    else:
        deck=attr(t,'Printed','角标与文字',-980,710)
        blended=mix(t,'MIX','暖白纸',-714,442)
        blended.inputs[1].default_value=linear([255,254,252])
        ln(t,deck,'Fac',blended,0);ln(t,original,0,blended,2)
    ao=attr(t,'Contact','浮雕柔影',-714,87)
    covered=mix(t,'MULTIPLY','低光',-455,453)
    porcelain=mix(t,'MIX','白模底色',-715,753,0.)
    porcelain.inputs[2].default_value=(.092,.086,.129,1.) if panel else (.585,.587,.639,1.)
    ln(t,blended,0,porcelain,1);drive(porcelain.inputs[0],7)
    ln(t,porcelain,0,covered,1);ln(t,ao,'Color',covered,2)
    dbg=mix(t,'MIX','仅看高光',-198,463,0.);dbg.inputs[2].default_value=(.009,.012,.025,1.)
    ln(t,covered,0,dbg,1);drive(dbg.inputs[0],11)
    alb=mix(t,'MULTIPLY','固有色保留',38,470)
    alb.inputs[2].default_value=(.755,.695,.727,1) if not panel else (.644,.571,.587,1)
    ln(t,dbg,0,alb,1)
    bsdf=node(t,'ShaderNodeBsdfPrincipled','哑光卡纸',555,510,237)
    tint=mix(t,'MULTIPLY','漫反射',47,200);tint.inputs[2].default_value=(.245,.235,.24,1) if not panel else (.378,.36,.357,1.)
    ln(t,dbg,0,tint,1);ln(t,tint,0,bsdf,'Base Color');ln(t,alb,0,bsdf,'Emission Color');bsdf.inputs['Emission Strength'].default_value=1.
    bsdf.inputs['Specular IOR Level'].default_value=.135 if not panel else .21
    bsdf.inputs['Roughness'].default_value=.75
    if panel:
        norm=tex(t,nrm,'菱格斜面',-1000,-181);ln(t,uv,0,norm,0)
        normal=node(t,'ShaderNodeNormalMap','局部空间  /  +Y',-715,-232,180);normal.space='OBJECT';normal.inputs['Strength'].default_value=.78
        ln(t,norm,0,normal,'Color');ln(t,normal,0,bsdf,'Normal')
        mr=node(t,'ShaderNodeMapping','粗糙度校准',-742,-518,177)
        mr.inputs[3].default_value=(2.711*W/2544,1,1);mr.inputs[1].default_value=(-.55/2544,-.97/3184,0.)
        rt=tex(t,rough,'底板粗糙度',-437,-502)
        ln(t,uv,0,mr,0);ln(t,mr,0,rt,0);ln(t,rt,0,bsdf,'Roughness')
    for a in bsdf.inputs:
        if not a.is_linked and a.name not in ['Emission Strength','Specular IOR Level','Roughness']:a.hide=True
    ln(t,bsdf,0,node(t,'ShaderNodeOutputMaterial','成画',908,505),0)
    for a in t.nodes:a.select=False
    t.nodes.active=original
    return m
# Ground-contact shadow as mesh vertex colour, continuous below the floating elements.
p1=avg(avg(shape,7),6)
p2=avg(avg(shape,18),15)
p3=avg(avg(shape,34),22)
shade=p1*.46+p2*.36+p3*.18
def stock(xy,amp):
    a=shade[np.int32(np.clip(xy[:,1]-3,0,H-1)),np.int32(np.clip(xy[:,0]+2,0,W-1))]
    return (1-amp*a[:,None]*np.array([.68,.73,.70,0.])).astype('f')
def page():
    # Corner inscriptions and the lower signature retain their original UV registration.
    X,Y=np.meshgrid(np.linspace(0,W,214),np.linspace(0,H,301))
    ids,q=grid(np.ones((300,213),bool))
    cx=np.clip(X,24,W-24);cy=np.clip(Y,24,H-24)
    rad=np.sqrt((X-cx)**2+(Y-cy)**2)
    d=np.maximum(abs(X-cx),abs(Y-cy))/np.maximum(rad,.001)
    xy=np.stack(((cx+(X-cx)*d).ravel(),(cy+(Y-cy)*d).ravel()),axis=-1)
    keep=((X<108)&(Y<163))|((X>735)&(Y>1031))|((X>135)&(X<257)&(Y>1062)&(Y<1097))
    a=mesh('象牙白   ·   角标与纸面',body,xy,q,attrib=[('Printed','FLOAT',keep),('Contact','FLOAT_COLOR',stock(xy,.53))],z=-.006)
    a.data.materials.append(inkmat('02   /   象牙白  ·  纸面'))
    return a
def checker():
    # The untouched diamond tile at the top right is continued underneath the subject.
    # Reflection across diamond centres reproduces the pattern in newly exposed areas.
    x0,x1=75.45,788.28;y0,y1=114.17,1070.32
    dx=(x1-x0)/13;dy=(y1-y0)/13
    n,m=15,20
    I,J=np.meshgrid(np.arange(13*n+1),np.arange(13*m+1))
    U=x0+dx*I/n;V=y0+dy*J/m
    xy=np.stack((U.ravel(),V.ravel()),axis=1)
    xmirror=(1-np.abs((I/n)%2-1));ymirror=(1-np.abs((J/m)%2-1))
    # Upper and lower halves meet along a row of diagonal intersections.
    sx=x0+(10+xmirror)*dx
    sy=y0+(2-ymirror)*dy
    uv=coords(np.stack((sx.ravel(),sy.ravel()),axis=1))
    ids,q=grid(np.ones((13*m,13*n),bool))
    b=mesh('绯红   ·   菱格底纹',body,xy,q,uv=uv,attrib=[('Contact','FLOAT_COLOR',stock(xy,.97))],z=-.001)
    b.data.materials.append(inkmat('03   /   绯红  ·  压纹',True))
    return b
paper=page();panel=checker()
def metal(name,rgb,m=.75,rough=.29,light=.14):
    ma,t=material(name);ma.diffuse_color=linear(rgb)
    a=node(t,'ShaderNodeBsdfPrincipled','金属与磨砂',-150,350,254)
    a.inputs['Base Color'].default_value=linear(rgb)
    a.inputs['Metallic'].default_value=m;a.inputs['Roughness'].default_value=rough
    a.inputs['Emission Color'].default_value=linear(rgb);a.inputs['Emission Strength'].default_value=light
    ln(t,a,0,node(t,'ShaderNodeOutputMaterial','表面',186,346),0)
    return ma
gold=metal('04   /   香槟金切边',(224,156,82),.83,.238,.176)
wine=metal('05   /   深绛红漆',(62,14,33),.57,.31,.177)
ink=metal('06   /   墨线',(33,21,33),.21,.51,.13)
def ribbon(name,coll,profiles,materials,indices):
    # Concentric contours form a continuous rounded bevel with lacquer and metallic inlays.
    verts=[];faces=[];mi=[]
    for k,(cx,cy,w,h,rad,z) in enumerate(profiles):
        loops=[]
        for (tx,ty,start) in [(1,-1,-pi/2),(1,1,0),(-1,1,pi/2),(-1,-1,pi)]:
            for a in np.linspace(start,start+pi/2,19):
                x=cx+tx*(w/2-rad)+cos(a)*rad
                y=cy+ty*(h/2-rad)+sin(a)*rad
                loops.append(((x-W/2)/unit,(H/2-y)/unit,z/unit))
        N=len(loops)
        verts+=loops
        if k:
            for j in range(N):
                u=(k-1)*N+j;v=(k-1)*N+(j+1)%N
                faces.append((u,v,v+N,u+N))
                mi.append(indices[k-1])
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces)
    for m in materials:me.materials.append(m)
    for a,i in zip(me.polygons,mi):a.material_index=i;a.use_smooth=True
    me.update();o=obj(name,me,coll);o.rotation_euler=(pi/2,0,0)
    return o
rim=ribbon('金箔   ·   圆角牌边',body,[(W/2,H/2,W+2*x,H+2*x,24+x,z) for x,z in [(-2.8,-1.47),(-.6,-.53),(.38,-.28),(1.45,-.18),(2.15,-.25),(3.1,-.39),(4.2,-.27),(5.1,-.12),(5.84,-.63),(6.32,-1.43),(6.4,-2.2),(6.4,-5.6),(6.2,-6.8),(5,-8)]],[gold,wine],[0,0,0,0,1,1,0,0,0,0,1,0,0])
border=ribbon('绯红   ·   菱格细边',body,[(431.865,592.245,712.83+v*2,956.15+v*2,.08+v+.6,z) for v,z in [(-.5,0.),(.6,.05),(1.28,-.12),(1.42,-.82)]],[ink,gold],[0,1,1])
# Flat decal across the lower panel edge is part of the source illustration.
xy=np.array([[119,1047],[119,1096],[257,1096],[257,1047]],'f')
sig=mesh('White   ·   原画题字',body,xy,np.array([[0,1,2,3]]),z=.007)
ms,t=material('07   /   原画题字')
cc=tex(t,art,'原画',-641,242)
cut=node(t,'ShaderNodeMapRange','保留银色题字',-378,242,194)
cut.interpolation_type='SMOOTHSTEP'
for j,v in enumerate((.17,.425,0.,1.),1):cut.inputs[j].default_value=v
# A soft grey ink key isolates only the light signature over the dark tile.
rg=node(t,'ShaderNodeSeparateColor','通道',-364,487)
ln(t,cc,0,rg,0);ln(t,rg,1,cut,0)
upper=node(t,'ShaderNodeMapRange','去除纸白',-145,580,185)
for j,v in enumerate((.70,.963,1.,0.),1):upper.inputs[j].default_value=v
ln(t,rg,1,upper,0)
factor=matte(t,'墨色',100,202,'MULTIPLY');ln(t,upper,0,factor,0);ln(t,cut,0,factor,1)
em=node(t,'ShaderNodeEmission','银色',332,107);ln(t,cc,0,em,0)
trans=node(t,'ShaderNodeBsdfTransparent','透底',336,335)
a=node(t,'ShaderNodeMixShader','题字',587,399);ln(t,factor,0,a,0);ln(t,trans,0,a,1);ln(t,em,0,a,2)
ln(t,a,0,node(t,'ShaderNodeOutputMaterial','成画',815,393),0);sig.data.materials.append(ms)
# Velvet studio mat and long falloff, optically separated from the mount.
def velvet():
    X,Y=np.meshgrid(np.linspace(-360,W+360,210),np.linspace(-460,H+460,281))
    xy=np.stack((X.ravel(),Y.ravel()),axis=1)
    x=(xy[:,0]-W/2)/W;y=(xy[:,1]-H/2)/H
    u=np.maximum(abs(xy[:,0]-W/2-7)-W/2+24,0)
    v=np.maximum(abs(xy[:,1]-H/2-15)-H/2+24,0)
    distance=np.maximum(np.sqrt(u*u+v*v)-24,0)
    k=(.27+.73*(1-np.exp(-distance/32)))
    tint=(np.array([.017,.0058,.014])+np.exp(-((x+.40)**2+(y+.45)**2)*5.)[:,None]*[.068,.008,.007]+np.exp(-((x-.45)**2+(y-.34)**2)*5)[:,None]*[.014,.010,.028])
    col=np.c_[tint*k[:,None],np.ones(len(k))]
    ids,q=grid(np.ones((280,209),bool))
    ground=mesh('幕布   ·   暗红丝绒',studio,xy,q,attrib=[('Velvet','FLOAT_COLOR',col)],z=-.47)
    m,t=material('08   /   丝绒底色')
    a=attr(t,'Velvet','落影与暗角',-600,371)
    noise=node(t,'ShaderNodeTexNoise','细绒',-594,94)
    noise.inputs['Scale'].default_value=620;noise.inputs['Detail'].default_value=2.
    mult=mix(t,'MULTIPLY','微纹理',-242,304,.23);ln(t,a,0,mult,1);ln(t,noise,0,mult,2)
    e=node(t,'ShaderNodeEmission','暗底',-10,310);ln(t,mult,0,e,0)
    ln(t,e,0,node(t,'ShaderNodeOutputMaterial','输出',211,309),0)
    ground.data.materials.append(m)
velvet()
log('mount complete')
