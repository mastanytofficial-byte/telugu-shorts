"""Small animated inserts for details a stock shot cannot demonstrate."""
from math import sin,cos,pi
from PIL import ImageDraw
from design import dot,box,put,ease,ICE,WHITE,GOLD,INK


def diagram(im,name,i,p):
    d=ImageDraw.Draw(im)
    if name=='Floating ice' and i==5:
        # Show the same ice block rising from below to a partially submerged
        # equilibrium. The top stays above the waterline during the final hold.
        x,y=337,605
        box(d,x,y,274,250,35,INK)
        level=y-55
        base=level-10+round(71*(1-ease(min(1,p*1.75))))
        d.rounded_rectangle((x-48,base,x+48,base+96),radius=13,fill='#ebffff',outline=ICE,width=4)
        d.polygon([(x-38,base+12),(x+4,base+9),(x-42,base+56)],fill='#afe7ff')
        d.rectangle((x-112,level,x+112,y+100),fill='#1262a5')
        d.rounded_rectangle((x-48,max(level,base),x+48,base+96),radius=10,fill='#87d5f7')
        d.line((x-112,level,x+112,level),fill=WHITE,width=4)
        d.line((x-112,level-36,x-112,y+100,x+112,y+100,x+112,level-36),fill=ICE,width=5)
    elif name=='Honey bee communication' and i==5:
        distance_demo(im,p)
    elif name=='Sea salt' and i==5:
        runoff(im,p)
    elif name=='Sea salt' and i==2:
        x,y=333,622
        box(d,x,y,184,186,43,INK)
        for u,v,r in [(-36,-26,25),(0,-39,34),(36,-24,23)]:
            dot(d,x+u,y+v,r,WHITE)
        box(d,x,y-17,101,30,12,WHITE)
        for k in range(5):
            u=x+(k-2)*22
            v=y+10+round(48*((p*4+k*.43)%1))
            d.line((u,v,u-4,v+13),fill=ICE,width=6)
    elif name=='How eyes see' and i==5:
        result(im,p)
    elif name=='Stroop effect' and (i<3 or i==5):
        box(d,343,490,446,202,38,WHITE)
        put(im,343,493,'ఎరుపు',107,'#0649cf')
        if i==2:
            box(d,343,566,round(268*ease(p*2))+3,8,4,'#0649cf')
    elif name=='Popcorn kernel' and 1<=i<=4:
        # Cross-section. Free moisture turns to vapour before the shell bursts.
        x,y=333,644
        dot(d,x,y,116,WHITE)
        dot(d,x,y,112,INK)
        pop=ease((p-.32)*3.8) if i==4 else 0
        r=76+5*(i>=3)+int(4*p)
        if pop<1:
            dot(d,x,y,r,'#df741f')
            dot(d,x,y,r-10,'#ffdc78')
            dot(d,x,y,r-18,'#fff1bc')
        if i<=2:
            h=1 if i==1 else 1-ease(p*1.6)
            if h>.03:
                dot(d,x,y+10,23*h,'#279bd5')
                d.polygon([(x,y-32*h),(x-21*h,y+5),(x+21*h,y+5)],fill='#279bd5')
                dot(d,x-8*h,y+9,6*h,'#a6efff')
        if i>1:
            for j in range(14):
                a=j*2*pi/14+.3*sin(7*p+j)
                dist=(32+21*sin(4*p+2.8*j))*(ease(p*1.6) if i==2 else 1)
                dot(d,x+dist*cos(a),y+dist*sin(a),4+2*sin(4*p+j),'#1588bb')
        if i==3 or i==4:
            for j in range(6):
                a=j*pi/3
                def point(r,t=0):return (x+r*cos(a)-t*sin(a),y+r*sin(a)+t*cos(a))
                k=63+8*p
                d.line([point(41),point(k)],fill='#ae4b06',width=5)
                d.polygon([point(k+5),point(k-9,-9),point(k-9,9)],'#ae4b06')
        if pop:
            for j in range(7):
                a=j*2*pi/7+.7
                dot(d,x+62*pop*cos(a),y+62*pop*sin(a),(38+5*sin(j))*pop,WHITE)
            dot(d,x,y,66*pop,'#fff5d6')
    elif name=='Honey bee communication' and i in (2,3):
        x,y=324,646
        dot(d,x,y,113,GOLD)
        dot(d,x,y,109,INK)
        for z in range(-86,90,17):
            d.line((x,y+z,x,y+z+7),fill='#b1bcc6',width=3)
        d.arc((x-52,y-52,x+52,y+52),270,311,ICE,width=5)
        def point(t):return (x+.65*t,y-.76*t)
        d.line([point(-82),point(82)],fill=GOLD,width=5)
        u,v=point(82)
        d.polygon([(u+7,v-8),(u-16,v+2),(u+1,v+14)],GOLD)
        u,v=point(150*ease(p)-75)
        u+=4*sin(p*14*pi)
        dot(d,u-9,v-9,9,ICE)
        dot(d,u+9,v+8,9,ICE)
        dot(d,u,v,12,'#ffad31')
        d.line((u-8,v-7,u+8,v+7),fill=INK,width=5)
    elif name=='How eyes see' and 2<=i<=4:
        # Stylised section through the eye shows light, retina and outgoing signal.
        x,y=326,642
        box(d,x,y,386,203,75,INK)
        dot(d,x,y,90,WHITE)
        dot(d,x,y,78,'#254f68')
        d.ellipse((x-75,y-40,x-46,y+40),fill=ICE)
        for j in (-37,0,37):
            d.line([(x-157,y+j),(x-63,y+j),(x+74,y)],fill=GOLD,width=4)
        d.arc((x-78,y-78,x+78,y+78),310,410,'#ff9160',width=9)
        if i==3:dot(d,x+74,y,6+9*sin(p*pi*4)**2,WHITE)
        if i==4:
            d.line((x+81,y,x+163,y),fill=ICE,width=5)
            dot(d,x+83+79*((p*3)%1),y,11,GOLD)


def bus_scale(im,count,metres,p):
    # One bus spans 10 m on this ruler, including when the last bus overhangs.
    d=ImageDraw.Draw(im)
    size=min(196,int(408/max(count,metres/10)))
    x=337-round(size*max(count,metres/10)/2)
    y=181
    box(d,337,y,455,89,26,INK)
    for i in range(count):
        u=x+i*size
        box(d,u+size/2,y-8,size-4,39,9,GOLD)
        for j in range(5):
            w=(size-19)/5
            d.rectangle((u+9+w*j,y-21,u+6+w*(j+1),y-5),fill='#1d4050')
        for offset in (20,size-20):
            dot(d,u+offset,y+11,8,INK)
            dot(d,u+offset,y+11,5,WHITE)
    w=round(size*metres/10)
    if w>437:raise ValueError('Scale outside the safe area')
    d.line((x,y+29,x+w,y+29),fill='#3f5466',width=4)
    d.line((x,y+29,x+round(w*ease(p*2.8)),y+29),fill=ICE,width=5)
    for u in (x,x+w):
        d.line((u,y+22,u,y+37),fill=ICE,width=4)


def distance_demo(im,p):
    """Two straight waggle runs start at once. The longer one keeps moving."""
    d=ImageDraw.Draw(im)
    box(d,337,580,550,322,35,INK)
    put(im,337,465,'నేరుగా కదిలే సమయం',34,WHITE,limit=490)
    for y,title,duration,span in [(552,'దగ్గర',.32,122),(661,'దూరం',.74,280)]:
        put(im,150,y,title,37,ICE,limit=133)
        progress=min(1,p/duration)
        x=243+span*progress
        d.line((243,y,243+span,y),fill='#35435a',width=6)
        d.line((243,y,x,y),fill=GOLD,width=7)
        dot(d,243+span,y,8,GOLD)
        h=7*sin(34*pi*p) if progress<1 else 0
        for side in (-1,1):
            dot(d,x-5,y+side*15+h,10,'#9debec')
        d.ellipse((x-19,y-11+h,x+19,y+11+h),fill=GOLD)
        for u in (-7,3):
            d.line((x+u,y-9+h,x+u,y+9+h),fill='#522706',width=5)
        dot(d,x+16,y+h,7,'#ee9720')
        if progress==1:
            d.line([(x+31,y),(x+38,y+7),(x+51,y-8)],fill=ICE,width=4)


def runoff(im,p):
    """Show the path of dissolved material even if the estuary is hard to see."""
    d=ImageDraw.Draw(im)
    box(d,336,684,546,213,31,INK)
    d.polygon([(93,687),(150,596),(204,662),(228,637),(290,687)],fill='#967f73')
    d.polygon([(97,702),(150,630),(190,702)],fill='#c6aa90')
    d.polygon([(390,693),(453,662),(574,662),(574,721),(390,721)],fill='#1a76a6')
    def path(t):
        return 153+t*390,682+14*sin(3*pi*t)+9*t
    points=[path(j/100) for j in range(101)]
    d.line(points[:73],fill='#38aed1',width=20,joint='curve')
    for i in range(5):
        pos=min(1,max(0,1.6*p-i*.12))
        dot(d,*path(pos),7,GOLD)
    for x,label in [(155,'రాళ్లు'),(310,'నది'),(490,'సముద్రం')]:
        put(im,x,752,label,34,WHITE,limit=164)
    for x in (236,387):
        d.line((x-13,752,x+13,752),fill=ICE,width=4)
        d.polygon([(x+16,752),(x+3,744),(x+3,760)],fill=ICE)


def result(im,p):
    # A schematic continuation of the light/retina shot. The illuminated end
    # of the optic nerve leads to a small example image in the last panel.
    d=ImageDraw.Draw(im)
    x,y=337,688
    box(d,x,y,498,181,33,INK)
    put(im,x-122,y+47,'సంకేతాలు',32,ICE,limit=180)
    put(im,x+124,y+47,'దృశ్యం',32,WHITE,limit=170)
    wave=[]
    for j in range(125):
        a=(j-90*p)%42
        off=max(0,1-abs(a-17)/6)*-29+max(0,1-abs(a-25)/5)*15
        wave.append((x-182+j,y-21+round(off)))
    d.line(wave,fill=ICE,width=5,joint='curve')
    d.line((x-26,y-25,x+22,y-25),fill=GOLD,width=6)
    d.polygon([(x+32,y-25),(x+14,y-38),(x+14,y-12)],fill=GOLD)
    box(d,x+124,y-25,135,91,15,'#284763')
    r=ease(p*2.2)
    for j in range(6):
        angle=j*pi/3
        dot(d,x+124+22*cos(angle)*r,y-25+22*sin(angle)*r,14*r,'#ff957f')
    dot(d,x+124,y-25,15*r,GOLD)
