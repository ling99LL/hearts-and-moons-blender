"""Encode the Pages media. Run after film.py export. Keep the large master outside Git."""
import os,sys,subprocess
from pathlib import Path
p=Path(__file__).resolve().parents[1]
ff=os.environ.get('FFMPEG_BINARY','ffmpeg')
def encode(src,out,filters,*args):
    subprocess.run([ff,'-y','-v','error','-i',str(p/src),'-map_metadata','-1','-vf',filters,*args,str(p/'docs'/out)],check=True)
for d in ['images','media']:(p/'docs'/d).mkdir(exist_ok=True)
if 'tutorial' not in sys.argv:
    for which,name,width in [('V2','loop','750'),('compare','compare','1440')]:
        scale=f'scale={width}:-2:flags=lanczos'
        encode(f'previews/{which}.mp4',f'media/{name}.mp4',scale,'-an','-pix_fmt','yuv420p','-c:v','libx264','-crf','18','-preset','fast','-movflags','+faststart')
        encode(f'previews/{which}.mp4',f'images/{name}.jpg',scale,'-frames:v','1','-q:v','2','-update','1')
    for k in ['original','depth','normal','roughness']:
        src='assets/original/152729589.jpg' if k=='original' else f'assets/maps/{k}.jpg'
        encode(src,f'images/{k}.jpg','scale=848:-2:flags=lanczos','-frames:v','1','-q:v','2','-update','1')
    encode('illustrations/chapter-01-077.png','images/tutorial.jpg','scale=1280:720:flags=lanczos','-frames:v','1','-q:v','2','-update','1')
if 'images' not in sys.argv:
    encode('../Hearts-and-Moons-1080p.mp4','media/tutorial.mp4','scale=1280:720:flags=lanczos','-c:v','libx264','-b:v','1550k','-maxrate','2100k','-bufsize','3600k','-preset','fast','-g','60','-c:a','aac','-b:a','112k','-movflags','+faststart')
