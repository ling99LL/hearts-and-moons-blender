"""Animation choreography, including projected layers, actual Blender passes and graph links."""
from draw import *
def intro(c,t,n):
    cx=1427;cy=493
    for j,r in enumerate([427,450,522,535]):
        dot(c,cx,cy,r,gold,.21 if j%2 else .37,1.3)
        ang=.117*t+j*1.64
        diamond(c,cx+cos(ang)*r,cy+sin(ang)*r,7,gold,.94)
    alpha=ease(t,1.,2.15)
    framed(c,'V2',n,1100,57,654,872,alpha=alpha)
    if alpha<1:projected(c,still(art),cx,cy,547,772,-5+5*alpha,0,1-alpha)
    text(c,'HEARTS   &   MOONS',126,193,36,gold,'s')
    line(c,125,245,812,245,gold,.55)
    diamond(c,860,244,11,gold)
    text(c,'红心与月相',115,410+18*(1-ease(t,0,.56)),127,white,'b')
    text(c,'从一张插画到 2.5D 动画',122,514,62,gold,'b')
    text(c,'BLENDER   5.3     /     EEVEE',127,599,30,muted,'m')
    for j,(txt,sub) in enumerate([('01','网格置换'),('02','法线受光'),('03','分区高光')]):
        x=128+262*j;y=788;v=ease(t,.3+j*.15,.9+j*.15)
        text(c,txt,x,y,34,gold,'i',a=v);text(c,sub,x+63,y,32,white,'r',a=v)
        line(c,x,818,x+203*v,818,gold,.48)
def layers(c,t,n):
    for j in range(3,-1,-1):
        time=ease(t,.35+(3-j)*.28,4.48+(3-j)*.28)
        x=960+(323+426*j-960)*time
        turn=(36+4*sin(.55*t+j*.5))*time
        y=492+14*sin(.67*t+j*.32)*time
        projected(c,still(plate(j)),x,y,460,650,turn)
        vis=ease(t,3.9+j*.28,4.6+j*.28)
        current=0 if t<4.88 else (1 if t<7.4 else (2 if t<8.8 else 3))
        color=[gold,pink,ice,lilac][j]
        text(c,['原画','深度','法线','粗糙度'][j],x,875,36,color if current==j or t>10.4 else white,'b','center',vis)
        text(c,['COLOR','DEPTH','NORMAL','ROUGHNESS'][j],x,916,24,muted,'m','center',vis)
def depths(c,t,n):
    def relief():
        u=max(t-10.12,0)
        f=min(179,round(u*18.2))
        framed(c,'depth',f,1060,155,703,756)
        title(c,t,116,280,'02    /    MESH  DISPLACEMENT','从灰度到高度','沿局部 Z 轴置换网格顶点')
        for j,(label,val) in enumerate([('浮雕深度',f'{1.08*ease(f,12,74):.2f}'),('平滑次数','195'),('网格顶点','502,960')]):
            y=561+j*109;line(c,117,y-57,898,y-57,gold,.30)
            text(c,label,120,y,33,muted);text(c,val,888,y,46,gold,'s','right')
        text(c,'金色线条标示表面起伏',118,885,26,muted)
    change(c,t,10.1,lambda:prompt(c,2,t),relief)
def normals(c,t,n):
    def comparison():
        u=max(0,t-9.98)
        f=int((u*30+47)%180);zoom=.60-.22*ease(u,2,9)
        for a,key in enumerate(['plain','clay']):
            x=92+887*a
            slug(c,['法线强度  0.00','法线强度  0.93'][a],x,201,[muted,ice][a])
            framed(c,key,f,x,236,844,657,(.497,.424,zoom))
        text(c,'同一机位  ·  单灯移动',1830,200,26,muted,'r','right')
    change(c,t,9.99,lambda:prompt(c,3,t),comparison)
def rough(c,t,n):
    def compare():
        u=max(0,t-9.44);f=int(u*30+13)%180
        for j,key in enumerate(['flat','gloss']):
            x=91+889*j
            slug(c,['统一粗糙度  0.46','分区粗糙度  ·  指数 1.30'][j],x,192,[muted,lilac][j])
            framed(c,key,f,x,226,842,432,(.48,.364,.57))
            for k,(label,crop) in enumerate([('宝石',(.404,.20,.22)),('眼睛',(.475,.393,.236)),('金边',(.729,.307,.22))]):
                u=x+285*k
                framed(c,key,f,u,678,272,167,crop)
                text(c,label,u+136,892,26,muted,'r','center')
        text(c,'仅看高光  ·  已提高曝光',1830,193,25,muted,'r','right')
    change(c,t,9.46,lambda:prompt(c,4,t),compare)
def graph_nodes(c,items,wires,t):
    for x in range(90,1840,30):
        for y in range(260,860,30):dot(c,x,y,1.7,'99778B',.24)
    for a,b,port,delay in wires:
        x,y=items[a][:2];x+=items[a][2];y+=97
        X,Y=items[b][:2];Y+=97+port*48
        dest=items[a][5];d=(X-x)*.5
        path=sk.Path();path.moveTo(x,y);path.cubicTo(x+d,y,X-d,Y,X,Y)
        c.drawPath(path,paint('BFB4CF',.25,3))
        v=ease(t,delay,delay+.63)
        if v:
            length=sk.PathMeasure(path,False);p=sk.Path()
            length.getSegment(0,v*length.getLength(),p,True)
            c.drawPath(p,paint(dest,.95,4.5))
            m=length.getPosTan(v*length.getLength())[0];dot(c,m.x(),m.y(),7,dest)
    for j,(x,y,w,title1,rows,k,delay) in enumerate(items):
        alpha=.50+.50*ease(t,delay,delay+.37)
        h=83+48*len(rows)
        rect(c,x+4,y+7,w,h,'08060C',.57,11);rect(c,x,y,w,h,'2C2638',1,11)
        rect(c,x,y,w,57,k,.15*alpha,10)
        rect(c,x,y,w,h,k,.62*alpha,10,1.5)
        text(c,title1,x+20,y+39,28,k,'b',a=alpha,limit=w-38)
        for l,v in enumerate(rows):
            text(c,v,x+22,y+105+48*l,26,white,'r',a=alpha,limit=w-41)
        for l in range(len(rows)):
            if any(o==j and port==l for _,o,port,_ in wires):dot(c,x,y+97+48*l,8,white)
        if any(a==j for a,*_ in wires):dot(c,x+w,y+97,8,k)
def exact(node,key):
    return next(r for r in scene[node] if key in r['label'])
def nodes(c,t,n):
    def raw():
        for j in range(4):
            x=102+j*439; y=220-35*ease(t,1.5+j*.5,2.15+j*.5)
            img(c,still(plate(j)),x,y,399,568,mode='stretch',rad=7)
            text(c,['原画','深度','法线','粗糙度'][j],x+199,y+636,34,white,'b','center')
            text(c,'sRGB' if j==0 else 'Non-Color',x+199,y+690,32,gold if not j else ice,'m','center')
    def geo():
        v=t-5.98
        slug(c,'几何节点    /    局部 Z 轴置换',92,204,ice)
        text(c,'V2    ·    主要连接',1826,199,26,muted,'r','right')
        assert exact('geo','柔化落差')['type']=='BLUR_ATTRIBUTE'
        assert exact('geo','法向置换')['type']=='SET_POSITION'
        items=[(92,387,255,'图像纹理',['深度 · 非彩色','Relief UV'],gold,0),
        (425,387,247,'模糊属性',['灰度值','迭代  195'],ice,1.25),
        (757,387,315,'高度换算',['减底板  0.254','压缩  ×0.50 +0.307','深度  ×1.08','牌边收平'],lilac,2.6),
        (1150,387,267,'合并 XYZ',['Z  ·  高度','X / Y  ·  0'],ice,4.2),
        (1504,387,320,'设置位置',['偏移量','输出浮雕网格'],gold,5.45)]
        graph_nodes(c,items,[(0,1,0,.76),(1,2,0,2.1),(2,3,0,3.7),(3,4,0,5.)],v)
        text(c,'高度 = (平滑深度 − 0.254) × 0.50 + 0.307',960,799,37,white,'r','center')
        text(c,'再乘以浮雕深度和边缘权重',960,866,31,muted,'r','center')
    def mat():
        v=t-12.92
        slug(c,'着色器节点    /    原理化 BSDF',92,204,lilac)
        text(c,'V2    ·    主要连接',1826,199,26,muted,'r','right')
        assert exact('mat','物体空间')['type']=='NORMAL_MAP'
        assert exact('mat','纸面受光')['type']=='BSDF_PRINCIPLED'
        items=[(142,263,310,'原画',['sRGB'],gold,0),(142,480,310,'法线贴图',['Non-Color'],ice,0),
          (142,696,310,'粗糙度贴图',['Non-Color'],lilac,0),
          (685,263,400,'颜料与高光',['保留原画线条'],gold,.8),
          (685,480,400,'法线贴图节点',['物体空间  ·  +Y 向上','强度  0.93'],ice,1.6),
          (685,696,400,'粗糙度校正',['权重  1.00','灰度指数  1.30'],lilac,3.6),
          (1364,432,405,'原理化 BSDF',['基础色','法线','粗糙度','输出至材质表面'],pink,2.4)]
        graph_nodes(c,items,[(0,3,0,.1),(3,6,0,.76),(1,4,0,1.2),(4,6,1,2.15),(2,5,0,3.4),(5,6,2,4.25)],v)
    def alignment():
        v=ease(t,21.2,23.95)
        for j in range(2):
            x=97+890*j
            slug(c,['全图拉伸','校准取样范围'][j],x,204,pink if j==0 else ice)
            w=828;h=638;u=v*j
            img(c,still(art),x,239,w,h,crop=(.519,.373,.662))
            c.save();c.clipRect(R(x,239,w,h))
            # Overlay the same data window, varying the roughness coordinate scale.
            m=still(plate(3));scale=1.-(1.-2.711*849/2544)*u
            sw=849*.662;sh=sw*(h/w)
            sr=R(((.519*849-sw/2)/849*2544)*scale-.55*u,(.373-sh/2400)*3184+.97*u,sw/849*2544*scale,sh/1200*3184)
            c.drawImageRect(m,sr,R(x,239,w,h),samp,paint(white,.54))
            for px,py in [(.448,.383),(.54,.366),(.698,.338)]:
                a=x+w*(.5+(px-.519)/.662);b=239+h*(.5+(py-.373)/(sh/1200))
                dot(c,a,b,30,gold,.93,2.6);line(c,a-40,b,a+40,b,gold,.84,1.4)
            c.restore()
        text(c,'粗糙度    /    Scale X  %.4f'%(1.-(1.-2.711*849/2544)*v),1819,920,25,gold,'m','right')
    if t<6.47:change(c,t,5.94,raw,geo)
    elif t<13.43:change(c,t,12.90,geo,mat)
    elif t<20.02:change(c,t,19.49,mat,alignment)
    else:alignment()

