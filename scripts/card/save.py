guide=bpy.data.texts.new("01   红心与月相   ·   使用说明")
guide.write("""红 心 与 月 相     /     2.5D 浮雕插画

01    观看与渲染
在「演示」中按空格播放。使用小键盘 0 回到镜头，按 Z 选择「渲染」查看实际灯光。
时间线包括第 1 到 180 帧，30 fps，时长 6 秒。第 181 帧与开头相同，输出时跳过。
第 1 帧为正面。第 46、136 帧分别向右、向左观察。第 91 帧为近景。
F12 渲染单帧。Ctrl + F12 将整段动画输出到工程旁的 renders 文件夹。

02    对照灯光和视差
选中「人物与月相浮雕」，在扳手面板打开「视差与光照」。
    浮雕深度    1.08     停在第 46 帧，改成 0 再调回，可以看出皇冠、手牌与底纹的间距。
    深度平滑    47       平滑相邻顶点的高度差，减轻 JPEG 产生的小凹凸。
    受光比例    1.00     设为 0 可看浮雕上的原画色彩。试光时请设回 1。
    法线强度    0.93     设为 0 可去掉局部的明暗起伏。
    白模对照    0.00     设为 1 可以检查头发、五官和衣褶的立体感。
    基础粗糙度  0.46     减小此值会收窄高光。调节时保留一盏条形灯方便观察。
    粗糙贴图权重 1.00    设为 0 使用全局粗糙度，设回 1 使用贴图分区。
    灰度指数    1.30     设为 1 取原始值。增大后中灰区域更有光泽。
    仅看高光    0.00     设为 1 单独看浮雕反光。对照视频的高光画面另提高了曝光。
                            看彩色效果时请把「白模对照」和「仅看高光」都设为 0。

03    四张已打包的贴图
原画      849 × 1200    152729589.jpg，sRGB。签名、角标和 White 字样随纸面移动。
深度     3392 × 4794    depth.jpg，非彩色。白近黑远，沿人物网格的局部 Z 轴置换。
法线     3392 × 4794    normal.jpg，非彩色。物体空间，绿色朝上，蓝色朝向镜头。
粗糙度   2544 × 3184    roughness.jpg，非彩色。暗部更光滑，亮部更哑光。
粗糙度图右边留白较宽。材质中的「边框对齐」按原画的菱格边线和五官重新标定了 UV。
菱格底板从原画干净的菱格单元连续铺开，填补人物移动后露出的区域。金色圆角外沿是独立网格。
全部材质、灯光、摄像机和几何节点都保存在工程内，无需另装插件。

04    运镜范围
当前相机从正面左右各摆约 7.3°。单幅原画只提供了正面的信息。
发梢在牌边逐渐收平。大角度转动会暴露遮挡区域，建议用小幅运镜。
""")
guide.cursor_set(0,character=0)
for im in [art,depth,nrm,rough]:
    assert im.packed_file and im.packed_file.data==Path(im.filepath).read_bytes(),im.name
    im.filepath_raw='//../assets/'+Path(im.filepath).relative_to(root).as_posix()
    for pf in im.packed_files:pf.filepath=im.filepath
for a in S.objects:
    if a.type=='MESH':
        assert not a.data.validate(verbose=False,clean_customdata=False),a
assert not list(mod.node_warnings)
assert len([im for im in bpy.data.images if im.packed_file])==4
# Neatly separate the geometry settings from look controls in the node graph.
for nd in geo.nodes:
    if nd.type=='COMBINE_COLOR':nd.location=(154,-105)
    elif nd.name=='边沿收平':nd.location=(414,-80)
    elif nd.name=='光泽调节':nd.location=(401,-405)
    elif nd.name.startswith('权重'):nd.location=(690,-407)
    if nd.type=='INPUT_ATTRIBUTE' and nd.name.startswith('轮廓'):nd.label='前景深度坐标'
for nd in mat.node_tree.nodes:
    if nd.name=='发梢过渡':nd.location=(-764,-490);nd.width=169
    if nd.type=='UVMAP':nd.uv_map='Print UV'
    if nd.type=='TEX_IMAGE' and nd.image==art:nd.select=True;mat.node_tree.nodes.active=nd
    else:nd.select=False
for o in S.objects:o.select_set(o==hero)
ctx.view_layer.objects.active=hero
def viewport(area,sp,camera_view=True):
    sp.overlay.show_overlays=False
    sp.show_gizmo=False
    sp.show_region_ui=False
    sp.show_region_toolbar=False
    sp.clip_start=.01
    sp.clip_end=180
    sp.camera=camera
    region=sp.region_3d
    region.view_location=(0,0,0)
    region.view_distance=11.
    if camera_view:
        region.view_rotation=Euler((pi/2,0,0)).to_quaternion()
        region.view_perspective='CAMERA'
        region.view_camera_offset=(0,0)
        # Match camera height to the actual area, with room for the timeline/header.
        region.view_camera_zoom=max(-25,min(14,50*(2*math.sqrt(.86*area.height/area.width*.75)-math.sqrt(2))))
    else:
        region.view_rotation=Euler((pi*.39,0,-.8)).to_quaternion()
        region.view_perspective='ORTHO'
    sh=sp.shading
    sh.background_type='VIEWPORT';sh.background_color=(.031,.035,.047)
    sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_object_outline=False;sh.show_shadows=False
    sh.use_scene_world=True;sh.use_scene_lights=True
    sh.use_scene_lights_render=True;sh.use_scene_world_render=True
    sh.type='MATERIAL'
def fit_nodes(scr,area):
    try:
        with ctx.temp_override(window=ctx.window,screen=scr,area=area,region=next(rg for rg in area.regions if rg.type=='WINDOW')):
            if bpy.ops.node.view_all.poll():bpy.ops.node.view_all()
    except Exception as e:print('Node fit',repr(e))
for scr in bpy.data.screens:
    prev=scr.name
    for area in scr.areas:
        sp=area.spaces.active
        if area.type=='VIEW_3D' and prev in {'Layout','Shading','Animation','Geometry Nodes','Scripting','UV Editing'}:
            viewport(area,sp,not (prev=='Geometry Nodes' or (prev=='Animation' and area.width<620)))
        if area.type=='PROPERTIES' and prev in {'Layout','Geometry Nodes','Animation','Scripting'}:
            try:sp.context='MODIFIER'
            except Exception: pass
        if area.type=='TEXT_EDITOR':
            sp.text=guide;sp.show_line_numbers=False;sp.show_word_wrap=True;sp.font_size=15;sp.show_syntax_highlight=False;sp.show_line_highlight=False;sp.top=0
        if area.type=='IMAGE_EDITOR' and prev in {'UV Editing','Shading'}:
            sp.image=art if prev=='UV Editing' else nrm
        if area.type=='NODE_EDITOR' and prev in {'Shading','Geometry Nodes'}:
            sp.show_region_ui=False
            sp.show_region_toolbar=False
            # The active relief supplies the tree in each editor.

for old,new in [('Layout','演示'),('Animation','运镜'),('Shading','材质'),('Geometry Nodes','深度'),('Scripting','说明')]:
    bpy.data.workspaces[old].name=new
# A separate path for any future rerender protects the supplied previews.
r.image_settings.media_type='VIDEO'
r.image_settings.file_format='FFMPEG'
r.image_settings.color_mode='RGB'
r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264'
r.ffmpeg.constant_rate_factor='CUSTOM';r.ffmpeg.custom_constant_rate_factor=15
r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='NONE'
r.ffmpeg.gopsize=30
r.filepath='//renders/红心与月相_'
r.use_file_extension=True
r.resolution_percentage=100
S.eevee.taa_render_samples=32
S.frame_set(1);ctx.view_layer.update()
ctx.preferences.filepaths.file_preview_type='CAMERA'

ctx.preferences.filepaths.save_version=0
outdir.mkdir(exist_ok=True)
out=outdir/'V1.blend'
assert not out.exists()
log('Saving',out)
bpy.ops.wm.save_as_mainfile(filepath=str(out),check_existing=False,relative_remap=False,compress=True)
log('Saved',out.stat().st_size)
