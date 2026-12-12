"""Rebuild one or more editable silent chapter files and/or mux the full film."""
from endings import *
import time
ff=os.environ.get('FFMPEG_BINARY','ffmpeg')
def frames(i,which=None):
    pixels=np.zeros((1080,1920,4),'uint8')
    surface=sk.Surface(pixels,colorType=sk.ColorType.kBGRA_8888_ColorType)
    c=surface.getCanvas()
    if which is not None:
        for n in which:
            draw(c,i,n)
            surface.makeImageSnapshot().save(str(pics/f'chapter-{i+1:02}-{n:03}.png'),sk.kPNG)
        return
    out=media/f'shot-{i+1:02}.mp4'
    opts=['-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgra','-video_size','1920x1080','-framerate','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-crf','15','-threads','6','-preset','fast','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out)]
    p=subprocess.Popen([ff,*opts],stdin=subprocess.PIPE)
    try:
        for n in range((layout[i][2]-layout[i][1])*30):
            draw(c,i,n)
            p.stdin.write(pixels.data)
    finally:p.stdin.close()
    if p.wait():raise RuntimeError(out)
    print(i+1,layout[i][0],round(time.time()-stamp,1),out.stat().st_size,flush=True)
def export():
    out=root.parent/'Hearts-and-Moons-1080p.mp4'
    job=['-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i','editing/clips.txt','-i','editing/voice-48k.wav','-vf','ass=subtitles/zh-CN.ass:fontsdir=illustrations/fonts','-c:v','libx264','-crf','16','-preset','fast','-g','60','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-metadata','title=红心与月相 · 从一张插画到 2.5D 动画',str(out)]
    subprocess.run([ff,*job],cwd=root,check=True)
    print('Saved',out,flush=True)
if __name__=='__main__':
    stamp=time.time();args=sys.argv[1:]
    if 'proof' in args:
        for j,n in [(0,77),(1,210),(2,430),(3,510),(4,478),(5,374),(5,564),(6,118),(6,423),(7,544),(8,61),(9,67)]:frames(j,[n])
    else:
        for i in range(10):
            if not args or str(i+1) in args:frames(i)
        if not args or 'export' in args:export()

