# Bind the original four sources to the saved node graphs.
for nd in mat.node_tree.nodes:
    if nd.type=='TEX_IMAGE':nd.image={'01':art,'03':nrm,'04':rough}[nd.name[:2]]
next(s for s in geo.interface.items_tree if s.identifier=='Socket_2').default_value=depth
one(geo,'IMAGE_TEXTURE').inputs['Image'].default_value=depth
mod=hero.modifiers.new('红心   /   视差与光照','NODES')
mod.node_group=geo
mod.properties.inputs.Socket_2.value=depth
hero.data.materials.append(mat)
ctx.view_layer.objects.active=hero
hero.select_set(True)
hero.update_tag()
S.frame_set(1)
ctx.view_layer.update()
for data in (*bpy.data.node_groups,*bpy.data.materials):
    ref=data.library_weak_reference
    if ref:ref.filepath='//../blender/shaders.blend'
