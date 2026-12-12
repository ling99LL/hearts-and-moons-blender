"""Timeline drawing and media access. All coordinates in 1920 x 1080 pixels."""
from pathlib import Path
import os,sys,subprocess,math,json,functools,random
from math import sin,cos,pi,radians
import av,skia as sk,numpy as np
from functools import lru_cache
root=Path(__file__).resolve().parents[1]
assets=root/'assets';art=assets/'original/152729589.jpg'
media=root/'editing';pics=root/'illustrations'
layout=json.loads((root/'narration/chapters.json').read_text(encoding='utf8'))
scene=json.loads((media/'scene.json').read_text(encoding='utf8'))
gold='F0BF84';white='FFF6E9';muted='D3BDC4';pink='FF858F';ice='87DBDE';lilac='C3ADFB'
bases=['090A18','1E101F','34101C']
C=sk.Canvas
R=sk.Rect.MakeXYWH
samp=sk.SamplingOptions(sk.FilterMode.kLinear)
map_samp=sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kLinear)
def sat(x):return max(0.,min(1.,x))
def smooth(x):
    u=sat(x);return u*u*(3-2*u)
def ease(t,a,b):return smooth((t-a)/(b-a))
def col(s,a=1.):return (round(255*sat(a))<<24)+int(s,16)
def paint(c,a=1,w=None):
    p=sk.Paint(AntiAlias=True,Color=col(c,a))
    if w is not None:p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(w)
    return p
def line(c,x0,y0,x1,y1,color=gold,a=1.,w=1.):c.drawLine(x0,y0,x1,y1,paint(color,a,w))
def rect(c,x,y,w,h,color,a=1,r=0,edge=None):
    p=paint(color,a,edge)
    if r:c.drawRoundRect(R(x,y,w,h),r,r,p)
    else:c.drawRect(R(x,y,w,h),p)
def dot(c,x,y,r,color,a=1.,w=None):c.drawCircle(x,y,r,paint(color,a,w))
def poly(c,pts,color,a=1.,w=None):
    p=sk.Path();p.moveTo(*pts[0])
    for pt in pts[1:]:p.lineTo(*pt)
    p.close();c.drawPath(p,paint(color,a,w))
def diamond(c,x,y,r,color=gold,a=1.,w=None):poly(c,[(x,y-r*1.35),(x+r,y),(x,y+r*1.35),(x-r,y)],color,a,w)
def glow(c,x,y,r,tint,a):
    p=sk.Paint(AntiAlias=True);p.setShader(sk.GradientShader.MakeRadial((x,y),r,[col(tint,a),col(tint,0)]))
    c.drawCircle(x,y,r,p)
@lru_cache(None)
def face(kind):
    folder=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
    file=folder/{'r':'msyh.ttc','b':'msyhbd.ttc','i':'georgiai.ttf','m':'consola.ttf','e':'segoeui.ttf','s':'georgia.ttf','h':'segoeuib.ttf'}[kind]
    if not file.exists():file=pics/'fonts/MoonText.ttf'
    return sk.Typeface.MakeFromFile(str(file))
@lru_cache(200)
def font(size=32,kind='r'):
    f=sk.Font(face(kind),size);f.setSubpixel(True);f.setEdging(sk.Font.Edging.kAntiAlias);return f
def text(c,t,x,y,size=32,color=white,kind='r',align='left',a=1,limit=None):
    if a<=0:return
    if kind in ['m','s','e','h','i'] and any(ord(ch)>0x2fff for ch in t):kind='r'
    f=font(size,kind)
    if limit and f.measureText(t)>limit:f=font(int(size*limit/f.measureText(t)),kind)
    if align=='center':x-=f.measureText(t)/2
    if align=='right':x-=f.measureText(t)
    c.drawString(t,x,y,f,paint(color,a))
@lru_cache(20)
def still(path):
    data=sk.Data.MakeFromFileName(str(path))
    im=sk.Image.MakeFromEncoded(data)
    if im is None:raise ValueError(path)
    im=im.makeRasterImage()
    return im.withDefaultMipmaps() if im.width()>780 else im
def img(c,im,x,y,w,h,crop=None,a=1,mode='cover',rad=0):
    if a<=0:return
    iw,ih=im.width(),im.height()
    if crop is None:cx,cy,frac=(.5,.5,1.)
    else:cx,cy,frac=crop
    sw,sh=iw*frac,ih*frac
    if mode=='cover':
        if sw/sh>w/h:sw=sh*w/h
        else:sh=sw*h/w
    elif mode=='fit':
        zoom=min(w/sw,h/sh)
        x+=(w-sw*zoom)*.5;y+=(h-sh*zoom)*.5;w=sw*zoom;h=sh*zoom
    left=max(0,min(iw-sw,cx*iw-.5*sw));top=max(0,min(ih-sh,cy*ih-.5*sh))
    if rad:
        c.save();c.clipRRect(sk.RRect.MakeRectXY(R(x,y,w,h),rad,rad),True)
    c.drawImageRect(im,R(left,top,sw,sh),R(x,y,w,h),map_samp if im.hasMipmaps() else samp,paint('FFFFFF',a))
    if rad:c.restore()
def pic(c,source,x,y,w,h,**kw):img(c,still(source),x,y,w,h,**kw)
class Video:
    def __init__(self,path):
        self.ctx=av.open(str(path));self.st=self.ctx.streams.video[0];self.st.thread_count=2
        self.n=self.st.frames;self.cache={};self.reset()
    def reset(self):
        self.ctx.seek(0);self.it=self.ctx.decode(video=0);self.cur=-1;self.last=None
    def frame(self,n):
        n=int(n)%self.n
        if n in self.cache:return self.cache[n]
        if self.cur>n:self.reset()
        while self.cur<n:
            self.last=next(self.it);self.cur+=1
        if getattr(self,'k',-1)!=n:
            self.im=sk.Image.fromarray(np.ascontiguousarray(self.last.to_ndarray(format='rgba')),colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kOpaque_AlphaType)
            self.k=n
            # A small window is played back and forth during the edge correction.
            if 123<=n<=147 and self.st.width>=1000:self.cache[n]=self.im
        return self.im
@lru_cache(10)
def clip(key):
    p=(root/'previews' if key in ('V1','V2') else media)
    return Video(p/f'{key}.mp4')
def vid(c,key,n,x,y,w,h,**kw):img(c,clip(key).frame(n),x,y,w,h,**kw)
def projected(c,im,x,y,w,h,angle,rz=0,opacity=1):
    # Perspective projection of a plane. The tilt and the vertical edges are computed in 3D.
    theta=radians(angle);z=radians(rz);dst=[]
    for u,v in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]:
        scale=1950/(1950+u*sin(theta))
        X=u*cos(theta)*scale;Y=v*scale
        dst.append((x+cos(z)*X-sin(z)*Y,y+sin(z)*X+cos(z)*Y))
    src=[(0,0),(w,0),(w,h),(0,h)]
    mat=sk.Matrix();mat.setPolyToPoly(src,dst);c.save();c.concat(mat)
    rect(c,9,12,w,h,'090716',.64*opacity,5)
    img(c,im,0,0,w,h,a=opacity,mode='stretch',rad=6)
    rect(c,-1,-1,w+2,h+2,gold,.68*opacity,6,1.6);c.restore()
def plate(n):return [art,assets/'maps/depth.jpg',assets/'maps/normal.jpg',assets/'maps/roughness.jpg'][n]
@lru_cache(2)
def backdrop():
    s=sk.Surface(1920,1080);c=s.getCanvas();c.clear(col('130F1C'))
    glow(c,50,70,1230,'721731',.53);glow(c,1810,950,1480,'382456',.48)
    glow(c,1840,45,720,'692436',.26)
    for x,y in [(10,20),(1890,1050)]:
        for r in [216,224,322,498]:dot(c,x,y,r,gold,.059,1.2)
    return s.makeImageSnapshot()
en=['HEARTS  &  MOONS','FOUR  LAYERS','DEPTH','NORMAL','ROUGHNESS','BLENDER  NODES','EDGE  CORRECTION','LIGHTS  &  CAMERA','SIDE  BY  SIDE','OPEN  PROJECT']
def header(c,i,t):
    text(c,'%02d'%(i+1),82,81,40,gold,'i')
    line(c,157,48,157,84,gold,.5,1)
    text(c,layout[i][0],188,80,35,white,'b')
    text(c,en[i],1488,74,25,muted,'m','right')
    for k in range(10):
        x=1542+k*32
        if k<9:line(c,x+7,66,x+25,66,gold,.26,1)
        diamond(c,x,66,6 if i==k else 4.1,gold,1 if k<=i else .38,None if k<=i else 1)
    line(c,82,115,1838,115,gold,.27)
    line(c,82,115,82+1756*sat(t/(layout[i][2]-layout[i][1])),115,gold,.92,2)
def footer(c):
    rect(c,0,958,1920,122,'100C16',.95)
    line(c,82,958,1838,958,gold,.26)
    for x in [103,1817]:
        line(c,x-19,1018,x+19,1018,gold,.36);diamond(c,x,1018,6.5,gold,.87)
def title(c,t,x,y,small,large,desc='',delay=0):
    v=ease(t,delay,delay+.55)
    text(c,small,x,y+10*(1-v),29,gold,'m',a=v)
    text(c,large,x,y+94+16*(1-v),62,white,'b',a=v)
    if desc:text(c,desc,x,y+159,31,muted,a=v)
def framed(c,key,n,x,y,w,h,crop=None,alpha=1):
    vid(c,key,n,x,y,w,h,crop=crop,a=alpha,rad=12)
    rect(c,x,y,w,h,gold,.35*alpha,12,1.5)
def slug(c,label,x,y,accent=gold):
    diamond(c,x+7,y-10,6,accent)
    text(c,label,x+32,y,29,white,'b')
def prompt(c,i,t):
    k=['depth','normal','roughness'][i-2]
    accent=[gold,ice,lilac][i-2]
    f=font(32,'e')
    p=(root/'prompts'/(k+'.txt')).read_text(encoding='utf-8').strip()
    rows=[];row=''
    for word in p.split():
        if f.measureText((row+' '+word).strip())>1050:rows.append(row);row=''
        row=(row+' '+word).strip()
    rows.append(row)
    im=still(plate(i-1))
    projected(c,im,370,523,484,684,-8*(1-ease(t,0,.60))+2*sin(.62*t),.4*sin(t))
    text(c,'GEMINI  NANO  BANANA  3',730,211,29,accent,'m')
    text(c,'英文参考提示词 · 补写',1832,210,26,muted,'r','right')
    text(c,['Depth Map','Normal Map','Roughness Map'][i-2],727,304,69,white,'i')
    line(c,730,347,1836,347,accent,.52)
    yh=min(50.,470/len(rows))
    for j,msg in enumerate(rows):
        text(c,msg,730,401+j*yh,32,'FFF3EB','e')
    y=890
    text(c,['白近黑远','物体空间  ·  +Y 向上','黑色光滑  ·  白色粗糙'][i-2],730,y,32,accent,'b')
    text(c,'暂停可读   /   仓库提供原文',1835,y,26,muted,'r','right')
def change(c,t,cut,first,second):
    if t<cut:first();return
    if t>=cut+.53:second();return
    v=ease(t,cut,cut+.53);x=1920*v
    first();c.save();c.clipRect(R(0,121,x,834));second();c.restore()
    line(c,x,126,x,948,gold,.85,3)
