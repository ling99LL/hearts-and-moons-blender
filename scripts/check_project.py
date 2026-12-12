"""Run with Blender in background. Test the distributed files without saving changes."""
import bpy
from pathlib import Path
import json,sys
p=Path(__file__).resolve().parents[1]
out=p/'rebuild'/'check'
render='--render-samples' in sys.argv
for title in ['V1','V2','tutorial']:
    bpy.ops.wm.open_mainfile(filepath=str(p/'blender'/(title+'.blend')))
    c=bpy.context
    s=c.scene
    for src in bpy.utils.blend_paths(absolute=False,packed=True):
        if not src:continue
        assert src.startswith('//'),src
        real=Path(bpy.path.abspath(src)).resolve()
        assert p in real.parents and real.exists(),src
    assert s.frame_start==1 and s.render.fps==30
    if title=='tutorial':
        assert s.frame_end==5400
        ed=s.sequence_editor
        movies=sorted([v for v in ed.strips if v.type=='MOVIE'],key=lambda x:x.left_handle)
        expected=json.loads((p/'narration/chapters.json').read_text(encoding='utf8'))
        cues=json.loads((p/'subtitles/cues.json').read_text(encoding='utf8'))
        assert len(movies)==len(expected)==10
        assert [v.content_duration for v in ed.strips if v.type=='SOUND']==[5400]
        for movie,(_,a,b,_) in zip(movies,expected):
            assert movie.left_handle==1+30*a and movie.right_handle==1+30*b
        subs=sorted([v for v in ed.strips if v.type=='TEXT'],key=lambda x:x.left_handle)
        assert [v.text for v in subs]==[l[2] for l in cues]
        assert (s.render.resolution_x,s.render.resolution_y)==(1920,1080)
        frames=[115,957,3055,5315]
    else:
        assert s.frame_end==180 and 'EEVEE' in s.render.engine
        assert len([o for o in s.objects if o.type=='LIGHT'])==(6 if title=='V1' else 8)
        images=[i for i in bpy.data.images if i.packed_file]
        assert len(images)==4
        for img in images:
            assert img.packed_file.data==Path(bpy.path.abspath(img.filepath)).read_bytes()
        h=next(o for o in s.objects if o.type=='MESH' and '浮雕' in o.name)
        assert len(h.data.vertices)==502960
        for n,v in [(3,1.08),(4,47 if title=='V1' else 195),(6,.93),(10,1.30)]:
            assert abs(getattr(h.modifiers[0].properties.inputs,f'Socket_{n}').value-v)<1e-5
        for frame in (1,46,91,136):
            s.frame_set(frame)
            assert not list(h.modifiers[0].node_warnings)
        s.eevee.taa_render_samples=10
        frames=[46]
    print('OK',title,'packed sources, relative paths, timing and controls',flush=True)
    if render:
        out.mkdir(parents=True,exist_ok=True)
        s.render.image_settings.media_type='IMAGE'
        s.render.image_settings.file_format='PNG'
        s.render.image_settings.color_mode='RGB'
        s.render.resolution_percentage=50
        for frame in frames:
            s.frame_set(frame)
            s.render.filepath=str(out/f'{title}-{frame}.png')
            bpy.ops.render.render(write_still=True)
            assert Path(s.render.filepath).exists()
