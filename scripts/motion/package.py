S.frame_set(1);ctx.view_layer.update()
assert S.eevee.use_shadows and not list(md.node_warnings)
for item in [pivot,camera]+[o.data for o in gain]:
    for d in item.animation_data.drivers:
        assert d.driver.is_valid and d.driver.is_simple_expression
assert all(img.packed_file and img.packed_file.data==Path(bpy.path.abspath(img.filepath)).read_bytes() for img in bpy.data.images if img.source=='FILE')
for a in S.objects:a.select_set(a==hero)
ctx.view_layer.objects.active=hero
guide=bpy.data.texts[0]
guide.name="01   红心与月相 V2   ·   说明"
guide.clear()
guide.write("""红 心 与 月 相    /    V2     流光

01   观看
在「演示」中按空格播放。按数字小键盘 0 可回到相机。按 Z 选择「渲染」预览灯光。
6 秒循环，30 帧/秒，1200 × 1600。输出第 1 至 180 帧，下一帧回到第 1 帧。
第 1 帧从正面开始，暖光从左扫过。第 46 帧右摆至 18°，冰蓝光落在头发和金边上。
第 91 帧推回正面，赤金光照亮右侧。第 136 帧向左摆到 18°，玫紫光扫过手套和月相。
F12 渲染单帧。Ctrl + F12 将动画输出到工程旁边的 renders 文件夹。

02   单独调运镜和灯光
在「00   /   摆幅与灯光控制」集合中选中「00   摆幅与灯光」。
在物体属性下方展开「自定义属性」，也可以按 N 查看「条目」中的自定义属性。
    01   左右摆角      18.00°     设为 7.3° 可接近第一版的水平摆幅。
    02   俯仰摆角       8.00°     调节镜头从上、下方看牌面的幅度。
    03   画面倾角       3.65°     设为 0 可取消绕镜头轴的倾斜。
    04   彩色轮廓光     1.00      控制两侧的红紫与青蓝灯。
    05   流动高光       1.00      控制皇冠、饰品和牌边的条形反射光。
    06   扫光强度       1.00      控制斜向扫过画面的聚光灯。
单个灯的颜色和位置关键帧保存在灯光集合。主光与补光保留投影。
每个参数都有默认值，鼠标停在数值上按退格键即可恢复。无需运行外部脚本。

03   材质
选中「人物与月相浮雕」，在修改器面板中调节「视差与光照」。
浮雕深度默认 1.08，设为 0 可以压平。平滑默认 195，大角度观察时可减轻轮廓拉伸。
受光比例默认 1，法线强度默认 0.93。白模对照和仅看高光初始均为 0，分别设为 1 即可检查。
基础粗糙度 0.46，粗糙贴图权重 1，灰度指数 1.30。权重设为 0 可比较统一粗糙度的效果。
原画、深度、法线和粗糙度四张图均已打包。粗糙度单独校准。深度图白近黑远，法线绿色朝上。
V2 让手牌与月相向轮廓内部采样深度，减少视角变化时的弯曲。几何节点压缩了相邻表面的高度差。
单幅原画构成的是正面浅浮雕。若额外增加摆幅或深度，发丝与金边等遮挡位置可能出现拉伸。
""")
guide.cursor_set(0,character=0)
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type=='TEXT_EDITOR':area.spaces.active.text=guide;area.spaces.active.top=0
        elif area.type=='VIEW_3D' and area.spaces.active.region_3d.view_perspective=='CAMERA':
            area.spaces.active.camera=camera
            area.spaces.active.shading.use_scene_lights=True
            area.spaces.active.shading.use_scene_world=True
r.filepath='//renders/红心与月相_V2_'
r.resolution_percentage=100;S.eevee.taa_render_samples=32;r.ffmpeg.custom_constant_rate_factor=13
assert r.image_settings.file_format=='FFMPEG'
assert ctx.window.workspace.name=='演示'
ctx.preferences.filepaths.file_preview_type='CAMERA';ctx.preferences.filepaths.save_version=0
outfolder.mkdir(exist_ok=True)
assert not dest.exists() and dest.resolve()!=source.resolve()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),check_existing=False,relative_remap=True,compress=True)
print('SAVED',str(dest),dest.stat().st_size)
