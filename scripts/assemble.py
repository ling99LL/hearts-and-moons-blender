"""Build the three-track Video Sequence Editor timeline in Blender 5.3."""
import bpy,sys,json
from pathlib import Path
p=Path(__file__).resolve().parents[1]
out=p/'blender/tutorial.blend'
temp=out.with_name('tutorial-building.blend')
bpy.ops.wm.read_factory_settings(app_template='Video_Editing')
ctx=bpy.context
ctx.preferences.filepaths.save_version=0
s=ctx.scene
s.name='红心与月相   /   3 分钟制作教程'
s.render.resolution_x=1920
s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.fps=30
s.render.fps_base=1
s.render.use_sequencer=True
s.frame_start=1
s.frame_end=5400
s.view_settings.view_transform='Standard'
s.sequencer_colorspace_settings.name='sRGB'
s.sync_mode='AUDIO_SYNC'
s.render.image_settings.media_type='VIDEO'
s.render.image_settings.file_format='FFMPEG'
s.render.ffmpeg.format='MPEG4'
s.render.ffmpeg.codec='H264'
s.render.ffmpeg.constant_rate_factor='CUSTOM'
s.render.ffmpeg.custom_constant_rate_factor=16
s.render.ffmpeg.gopsize=60
s.render.ffmpeg.audio_codec='AAC'
s.render.ffmpeg.audio_bitrate=192
s.render.ffmpeg.audio_mixrate=48000
s.render.filepath='//renders/Hearts-and-Moons_'
layout=json.loads((p/'narration/chapters.json').read_text(encoding='utf8'))
cues=json.loads((p/'subtitles/cues.json').read_text(encoding='utf8'))
ed=s.sequence_editor_create()
# Set the relative media base before creating the first strip.
ctx.workspace.name='剪辑  /  教程'
for scr in bpy.data.screens:
    for a in scr.areas:
        if a.type=='FILE_BROWSER':
            a.type='TEXT_EDITOR'
            sp=a.spaces.active
            doc=bpy.data.texts.get('章节索引') or bpy.data.texts.new('章节索引')
            if not doc.as_string().strip():
                doc.write('红心与月相   /   教程剪辑\n\n'+
                    '\n'.join(f'{x//60:02}:{x%60:02}    {name}' for name,x,_,_ in layout)+
                    '\n\n第 3 轨    双击修改字幕\n第 2 轨    章节镜头\n第 1 轨    普通话旁白\n\n时间线内按 Home 查看全片。\n完整镜头文件在 editing 目录。\n章节动效的源代码在 scripts 目录。\n')
                doc.cursor_set(0,character=0)
            sp.text=doc;sp.show_line_numbers=False;sp.show_word_wrap=True;sp.font_size=16;sp.show_syntax_highlight=False
        for sp in a.spaces:
            if sp.type=='FILE_BROWSER' and sp.params:
                sp.params.directory=b'//'+b'_'*800
                sp.params.directory=b'//'
bpy.ops.wm.save_as_mainfile(filepath=str(temp),check_existing=False,relative_remap=False,compress=True)
voice=ed.strips.new_sound('冰糖   /   普通话  ·  48 kHz','//../editing/voice-48k.wav',1,1)
voice.show_waveform=True
assert voice.content_duration==5400,voice.content_duration
for i,(name,l,r,words) in enumerate(layout,1):
    chapter=f'{i:02}   {name}'
    s.timeline_markers.new(chapter,frame=l*30+1)
    strip=ed.strips.new_movie(chapter,f'//../editing/shot-{i:02}.mp4',2,l*30+1)
    print(chapter,strip.content_duration)
    assert strip.content_duration==(r-l)*30,chapter
    strip.color_tag=['COLOR_06','COLOR_05','COLOR_02','COLOR_04','COLOR_08'][(i-1)%5]
font=bpy.data.fonts.load('//../illustrations/fonts/MoonText.ttf')
font.pack()
for i,(l,r,line) in enumerate(cues,1):
    a=round(l*30)+1;b=round(r*30)+1
    t=ed.strips.new_effect(name=f'{i:02}   {line}',type='TEXT',channel=3,frame_start=a,length=b-a)
    t.text=line;t.font=font;t.font_size=43
    t.color=(1.,.935,.83,1.);t.location=(.50,.058)
    t.blend_type='ALPHA_OVER';t.color_tag='COLOR_03'
    for f,alpha in [(a,0.),(a+2,1.),(b-2,1.),(b,0.)]:
        t.blend_alpha=alpha;t.keyframe_insert('blend_alpha',frame=f)
for n,name in [(1,'旁白'),(2,'章节画面'),(3,'中文字幕')]:
    next(x for x in ed.channels if x.number==n).name=name
for st in ed.strips:st.select=False
s.frame_set(78)
ctx.view_layer.update()
print('Strips',len(ed.strips),'Cues',len(cues))
bpy.ops.wm.save_as_mainfile(filepath=str(temp),relative_remap=False,compress=True,check_existing=False)
temp.replace(out)
