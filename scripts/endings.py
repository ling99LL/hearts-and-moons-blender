from chapters import *
def edges(c,t,n):
    # Slow down around the clearest left-hand view. Read the same frame on both sides.
    f=round(135*ease(t,0,3.3)+12*sin((t-3.3)*1.09)*ease(t,3.3,4.1))
    v=ease(t,2.07,3.6);switch=ease(t,5.95,6.75)-ease(t,8.98,9.75)
    for j,key in enumerate(['before','V2']):
        x=96+889*j
        slug(c,['原始深度采样','轮廓内采样'][j],x,207,[pink,ice][j])
        text(c,['平滑   47','平滑   195'][j],x+836,207,27,muted,'r','right')
        cx=.5+.19*v-.154*switch;cy=.47-.112*v+.50*switch
        frac=.998-.699*v+.244*switch
        framed(c,key,f,x,239,839,541,(cx,cy,frac))
    if t<9.1:
        text(c,'手牌直边与月相轮廓',960,871,41,gold,'b','center')
    else:
        u=ease(t,12.65,15.4)
        for x in [347,1370]:
            dot(c,x,861,66,muted,.94,2)
            for j in range(12):
                a=2*pi*j/12
                dist=69-(u*46 if x>900 else 0)
                dot(c,x+cos(a)*dist,861+sin(a)*dist,5.3,pink if x<900 else ice)
        text(c,'轮廓边缘',470,875,32,muted);text(c,'向内采样',1110,875,32,ice)
        line(c,731,864,1057,864,gold,.9,2);poly(c,[(1052,855),(1072,864),(1052,873)],gold)
def rig(c,t,n):
    data=scene['frames'][n%180];stage=sum(n>=x for x in [193,350,463])
    x0,y0=559,510
    def loc(x,y,z):
        return x0+62*x+37*y+90, y0-46*z-25*y-90
    for q in range(-6,7,2):
        line(c,*loc(-6,q,-.4),*loc(6,q,-.4),muted,.105)
        line(c,*loc(q,-6,-.4),*loc(q,6,-.4),muted,.105)
    for q in [2.5,4.8,6.8]:
        pts=[loc(q*cos(i*pi/45),q*sin(i*pi/45),0) for i in range(90)]
        poly(c,pts,muted,.17,1.35)
    projected(c,still(art),*loc(0,0,0),239,333,-26,0,.81)
    order=[0,0,1,0,2,2,1,3]
    for idx,(a,start) in enumerate(zip(data['lights'],order)):
        x,y=loc(*a['pos']);k=''.join(f'{int(255*min(1,j**.50)):02x}' for j in a['color'])
        u=1 if not start else ease(n,[0,193,350,463][start],[0,211,368,481][start])
        if u<.05:continue
        center=loc(0,-.2,0)
        size=17+3*sin(t+idx)
        poly(c,[(x,y),(center[0]-60,center[1]-39),(center[0]+60,center[1]+39)],k,.08*u)
        line(c,x,y,*center,k,.46*u,1.9)
        glow(c,x,y,54,k,.39*u);dot(c,x,y,size+4,'201323',u)
        dot(c,x,y,size+4,k,u,2.5)
        text(c,str(idx+1),x,y+8,23,k,'h','center',u)
    cam=data['camera'];x=563+cam[0]*15
    y=775+.66*cam[2]
    line(c,x,y-18,*loc(0,0,0),gold,.4,1.7)
    poly(c,[(x-16,y-21),(x+16,y-21),(x,y-35)],gold)
    rect(c,x-23,y-17,46,28,gold,1,5)
    text(c,'相机',x,y+45,25,gold,'b','center')
    label=['主光、补光与底光','加入两侧轮廓光','加入条形高光','加入斜向扫光','相机摆动与推近'][4 if t>=19.5 else stage]
    text(c,label,575,902,36,white,'b','center')
    text(c,'灯位投影    /    '+str([3,5,7,8][stage])+' 盏灯',93,189,28,gold,'b')
    framed(c,'lights',n,1171,153,570,760)
def duet(c,t,n):
    for j,key in enumerate(['V1','V2']):
        x=133+884*j
        framed(c,key,n,x,149,572,763)
        text(c,key,x+609,346,53,gold,'s')
        text(c,['±7.3°','±18°'][j],x+608,432,48,white,'s')
        line(c,x+611,478,x+754,478,gold,.61)
        text(c,['6 盏灯','8 盏灯'][j],x+609,555,33,muted,'b')
        text(c,['正交镜头','长焦透视'][j],x+609,622,29,muted)
        dot(c,x+690,747,60,gold,.33,1.8)
        q=sin(n/180*2*pi)*radians([7.3,18][j])
        for u in [-1,1]:
            line(c,x+690,y0:=747,x+690+sin(q)*65*u,y0+cos(q)*65*u,[ice,pink][j],1,3.5)
        diamond(c,x+690,747,6,white)
def outro(c,t,n):
    import qrcode
    q=qr()
    for i,r in enumerate([312,321,404]):
        dot(c,1486,510,r,gold,.26,1.25)
        a=.34*t+i*1.9;diamond(c,1486+cos(a)*r,510+sin(a)*r,8)
    text(c,'HEARTS  &  MOONS     /     BLENDER  5.3',137,247,32,gold,'m')
    text(c,'下载工程与提示词',128,377,95,white,'b')
    text(c,'github.com/ling99LL/',136,493,49,muted,'e')
    text(c,'hearts-and-moons-blender',134,572,61,gold,'h')
    line(c,138,638,998,638,gold,.56)
    for j,(label,d) in enumerate([('原画','项目方提供    /    152729589'),('贴图','Gemini Nano Banana 3'),('配音','小米 MiMo V2.5 TTS    /    冰糖')]):
        text(c,label,139,713+j*63,29,gold,'b');text(c,d,265,713+j*63,32,white,'r')
    size=len(q);m=11;side=m*size;xx=1486-side//2;yy=510-side//2
    rect(c,xx,yy,side,side,'FFFFFF',1,12)
    for row,v in enumerate(q):
        for j,on in enumerate(v):
            if on:rect(c,xx+j*m,yy+row*m,m,m,'170C18')
@lru_cache(1)
def qr():
    import qrcode
    q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,border=4)
    q.add_data('https://github.com/ling99LL/hearts-and-moons-blender');q.make(fit=True)
    return q.get_matrix()
def draw(c,i,n):
    t=n/30
    c.drawImage(backdrop(),0,0)
    if i!=0:header(c,i,t)
    [intro,layers,depths,normals,rough,nodes,edges,rig,duet,outro][i](c,t,n)
    footer(c)
    length=(layout[i][2]-layout[i][1])*30
    ov=1-ease(n,0,6) if n<7 else ease(n,length-6,length)
    if ov>0:rect(c,0,0,1920,1080,'140F1A',ov*.71)

