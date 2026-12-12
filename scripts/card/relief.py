def grow(a,k=1,op=np.maximum):
    for _ in range(k):
        p=np.pad(a,1,mode='edge')
        b=op(p[:,1:-1],op(p[:,:-2],p[:,2:]))
        a=op(b[1:-1],op(b[:-2],b[2:]))
    return a
def avg(a,n):
    b=np.pad(a,n,mode='edge')
    c=np.pad(b,((1,0),(1,0))).cumsum(axis=1,dtype='d').cumsum(axis=0)
    k=2*n+1
    return ((c[k:,k:]-c[:-k,k:]-c[k:,:-k]+c[:-k,:-k])/k**2).astype('f')
def nearest(valid):
    ny,nx=valid.shape
    y,x=np.indices(valid.shape,dtype='i')
    xp=np.maximum.accumulate(np.where(valid,x,-60000),axis=1)
    xm=np.minimum.accumulate(np.where(valid,x,60000)[:,::-1],axis=1)[:,::-1]
    xi=np.where(xm-x>x-xp,xp,xm);c=np.abs(xi-x);yi=y.copy()
    for rr in [range(1,ny),range(ny-2,-1,-1)]:
        for j in rr:
            k=j-rr.step
            ok=(c[j]>c[k]+1)
            c[j,ok]=c[k,ok]+1
            yi[j,ok]=yi[k,ok]
    return (yi,xi[yi,x])
def grid(mask):
    nx=mask.shape[1]+1
    q=np.arange((mask.shape[0]+1)*nx,dtype='i').reshape(-1,nx)[:-1,:-1][mask]
    f=np.stack((q,q+nx,q+nx+1,q+1),axis=1)
    used=np.zeros((mask.shape[0]+1)*nx,bool);used[f]=1
    return np.flatnonzero(used),(used.cumsum(dtype='i')-1)[f]
def coords(xy):
    return np.stack((xy[:,0]/W,1.-xy[:,1]/H),axis=-1).astype('f')
def mesh(name,coll,xy,faces,uv=None,attrib=(),z=0.,origin=(W/2,H/2)):
    me=bpy.data.meshes.new(name)
    xyz=np.zeros((len(xy),3),'f')
    xyz[:,0]=(xy[:,0]-origin[0])/unit;xyz[:,1]=(origin[1]-xy[:,1])/unit
    idx=np.asarray(faces,dtype='i').ravel()
    me.vertices.add(len(xy));me.vertices.foreach_set('co',xyz.ravel())
    me.loops.add(len(idx));me.loops.foreach_set('vertex_index',idx)
    me.polygons.add(len(faces));me.polygons.foreach_set('loop_start',np.arange(0,len(idx),faces.shape[1],dtype='i'))
    me.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    me.update(calc_edges=True)
    if uv is None:uv=coords(xy)
    me.uv_layers.new(name='Print UV').uv.foreach_set('vector',uv[idx].astype('f').ravel())
    for key,kind,val in attrib:
        a=me.attributes.new(key,kind,'POINT')
        a.data.foreach_set({'FLOAT_VECTOR':'vector','FLOAT':'value','FLOAT_COLOR':'color'}[kind],np.asarray(val,'f').ravel())
    me.update()
    o=obj(name,me,coll);o.location=vec((origin[0]-W/2)/unit,(H/2-origin[1])/unit,z)
    o.rotation_euler=(pi/2,0,0)
    return o
def relief():
    q=px(depth,1)
    y,x=np.indices((H,W),dtype='f');x+=.5;y+=.5
    X=np.int32(x*depth.size[0]/W);Y=np.int32(y*depth.size[1]/H)
    D=q[Y,X].astype('f')
    # The depth map describes a physical foreground, an inset field and the white paper.
    # Respect the original ink when deriving the boundary of the cut-out mesh.
    base=(D>73)
    c=px(art)
    col=c*255.
    red,green,blue=col.transpose(2,0,1)
    matte=lambda sample:np.amax(np.abs(col-np.array(sample,'f')),axis=2)
    dg=np.minimum(matte([79,67,67]),matte([177,59,59]))
    gridzone=(x>75.1)&(x<788.8)&(y>113.8)&(y<1070.9)
    near=grow(base,3)
    # Lock silhouette to colour transitions at the outer curls, enamel frame, cards and jewels.
    pure=(dg<19)&gridzone
    white=(col.min(2)>250)&(~gridzone)
    block=(x>118)&(x<261)&(y>1045)&(y<1094)
    metal=((red-green>24)&(green-blue>26))&((x>185)&(x<695)&(y>810)&(y<1050))
    special=(blue>green+12)&(blue>red+6)&(y>855)&(x>101)&(x<759)
    pale=(blue>110)&(green>110)&(red>115)&gridzone
    skin=(red>176)&(green>106)&gridzone
    silver=(green>75)&(green+4>red)&(blue>green)&((x<390)|(x>576))&(y>345)&(y<1050)
    shown=base|(near&(metal|special|pale|skin|silver))|metal
    shown&=~((pure|white)&grow(~base,4))
    shown&=~(block&(~base))
    # Very fine erased lines in the crown: follow the darker ink in the art.
    shown|=(~gridzone)&near&(col.max(2)<181)&(~block)
    shown|=(grow(base,1))&gridzone&(col.max(2)<49)&(y<326)&(x>247)&(x<466)&(dg>37)
    # Use a stable interior height coordinate on either side of the relief's outline.
    core=(D>=78)&(grow(D,1,np.minimum)>70)
    core |= (D>135)&(avg(base.astype('f'),1)>.44)
    ny,nx=nearest(core)
    idy=np.where(core,y,y[ny,nx])
    idx=np.where(core,x,x[ny,nx])
    sample=np.stack((idx/W,1.-idy/H,np.zeros_like(x)),axis=2)
    # Heights taper at the left and right edges where the painted hair leaves the card.
    clamp=np.clip((np.minimum(x,W-x)-2)/46,0,1);clamp=clamp*clamp*(3-2*clamp)
    solidity=shown.astype('f')
    confidence=np.clip((D-63.)/28.,0,1)
    opacity=.72*solidity+.28*confidence
    cov=avg(opacity,1)
    opacity=np.where(cov<.147,0.,.559*opacity+.441*cov)
    opacity=np.where((~shown)&(D<71),np.minimum(opacity,.23),opacity)
    edge=(grow(~base,3))&(D<88)
    damp=np.where(edge,.51,1.)
    # Preserve the negative space below the pointed gold heart.
    m=grow(shown,3)
    keep=m[1:,1:]|m[:-1,:-1]|m[:-1,1:]|m[1:,:-1]
    ids,f=grid(keep)
    x[:,0]=0;x[:,-1]=W
    xy=np.stack((x.ravel()[ids],y.ravel()[ids]),axis=1)
    attrs=[('Relief UV','FLOAT_VECTOR',sample.reshape(-1,3)[ids]),('Edge lock','FLOAT',clamp.ravel()[ids]),('Normal edge','FLOAT',damp.ravel()[ids]),('Silhouette','FLOAT',opacity.ravel()[ids])]
    # Calibrate the supplied 2544-pixel wide map using the true positions of the 714-pixel diamond panel.
    print('area',round(shown.mean(),4),'core',core.sum(),'verts',len(xy),'faces',len(f))
    ob=mesh('红心   ·   人物与月相浮雕',work,xy,f,attrib=attrs,z=.012)
    return ob,solidity
hero,shape=relief()
log('Relief ready')
gc.collect()
