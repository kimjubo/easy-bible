"""유화풍 추상 삽화를 그린다. 밑그림(장면 함수)을 만들고, 붓자국을 겹겹이 얹은 뒤 물감 두께에 빛을 준다.
사용법: python3 tools/paint.py [이름 ...]   필요: numpy, opencv"""
import sys, os, math, zlib
import numpy as np, cv2
W,H=1280,640; ASP=2.
OUT=os.path.join(os.path.dirname(__file__),'..','img')
def C(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); U,V=xx/W,yy/H

def noise(r,scale,oct=4):
    o=np.zeros((H,W),np.float32); a=1
    for k in range(oct):
        n=max(2,int(scale*2**k)); g=r.random((max(2,n//2)+1,n+1)).astype(np.float32)
        o+=a*cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC); a*=.5
    return (o-o.min())/(o.max()-o.min())
def ramp(t,*cs):  # 0~1 값을 색 띠로
    t=np.clip(t,0,1)*(len(cs)-1); cs=np.stack([C(c) for c in cs]); i=np.clip(t.astype(int),0,len(cs)-2); f=(t-i)[...,None]
    return cs[i]*(1-f)+cs[i+1]*f
def mix(im,c,m): 
    m=np.clip(m,0,1)[...,None]; return im*(1-m)+(C(c) if isinstance(c,str) else c)*m
def poly(im,pts,c,soft=3,a=1):
    m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.int32([(x*W,y*H) for x,y in pts])],1.,cv2.LINE_AA)
    if soft: m=cv2.GaussianBlur(m,(0,0),soft)
    return mix(im,c,m*a)
def line(im,pts,c,w,soft=1.5,a=1):
    m=np.zeros((H,W),np.float32); cv2.polylines(m,[np.int32([(x*W,y*H) for x,y in pts])],False,1.,w,cv2.LINE_AA)
    return mix(im,c,cv2.GaussianBlur(m,(0,0),soft)*a)
def dist(x,y,ax=1): return np.hypot((U-x)*ASP*ax,V-y)
def glow(im,x,y,c,rad,a=1,ax=1): return mix(im,c,a*np.exp(-(dist(x,y,ax)/rad)**2))
def disc(im,x,y,c,rad,a=1): return mix(im,c,a*np.clip((rad-dist(x,y))*60,0,1))
def rays(im,x,y,c,n,a,r,ph=0):
    t=np.arctan2(V-y,(U-x)*2); return mix(im,c,a*np.clip(np.sin(t*n+ph+2*noise(r,3,2)),0,1)**2*np.exp(-dist(x,y)*1.1))
def ridge(im,r,y,amp,c1,c2,sc=5):  # 산등성이 한 겹
    l=y+amp*(noise(r,sc,3)[H//2]-.5)*2; d=V-l[None,:]
    return mix(im,ramp(np.clip(d*2.2+.25*noise(r,9)-.1,0,1),c1,c2),np.clip(d*120,0,1))
def man(im,x,y,h,c,lean=0,robe=.30):  # 얼굴 없는 사람: 어깨가 둥근 긴 옷, 머리쓰개, 빛 받는 쪽
    k=robe/.30*.66/ASP; L=[(0,.0),(.12,.03),(.26,.12),(.35,.2),(.42,.42),(.52,.72),(.66,1)]  # (반너비, 위에서부터)
    def side(a,b): return [(x+lean*h*(1-t)+s*h*w*k,y-h*.8*(1-t)) for s,pts in((a,L),(b,L[::-1])) for w,t in pts]
    im=poly(im,side(-1,1),c,1.4); hx,hy=x+lean*h*1.08,y-h*.86
    q=C(c) if isinstance(c,str) else c; lit=np.clip(q*1.25+34,0,255); dk=q*.62
    im=poly(im,side(.1,1),dk,h*16,.55); im=poly(im,side(-.95,-.45),lit,h*10,.6)
    m=np.clip((1-np.hypot((U-hx)*ASP/(h*.092),(V-hy)/(h*.118)))*9,0,1); im=mix(im,q,m)
    m2=np.clip((1-np.hypot((U-hx+h*.02)*ASP/(h*.05),(V-hy+h*.01)/(h*.07)))*5,0,1); return mix(im,lit,m2*.6)
def waves(r,y0,f=34,amp=.5): 
    p=(V-y0)/(1-y0+1e-6); return .5+.5*np.sin(f*np.sqrt(np.clip(p,0,1))*3+5*noise(r,4)+U*9)*amp+.25*(noise(r,10)-.5)
def sea(im,r,y0,*cs,**k): return mix(im,ramp(waves(r,y0,**k),*cs),np.clip((V-y0)*90,0,1))

# ---------- 장면 ----------
def creation(r):
    d=dist(.6,.44); t=np.arctan2(V-.44,(U-.6)*2); s=noise(r,3)
    im=ramp(np.clip(1.05-d*1.15+.35*(s-.5)+.13*np.sin(t*3+d*9),0,1),'#070d1f','#12254a','#1f5570','#d98b34','#ffe9a8')
    im=sea(im,r,.74,'#08142b','#123a5c','#3a7f96','#f0b254'); return glow(im,.6,.44,'#fffbe6',.16)
def flood(r):
    im=ramp(V*1.2+.5*(noise(r,4)-.5),'#2b3446','#566579','#9aa4a6'); 
    for i in range(70):
        x,y=r.random(2); im=line(im,[(x,y*.6),(x-.03,y*.6+.16)],'#b9c3c8',2,1.5,.45)
    im=poly(im,[(.36,.5),(.66,.46),(.63,.62),(.41,.65)],'#4a2b18'); im=poly(im,[(.42,.43),(.6,.4),(.6,.48),(.43,.5)],'#7d4a24'); im=poly(im,[(.4,.44),(.5,.35),(.63,.4)],'#33190f')
    im=disc(im,.52,.445,'#ffcf6b',.022); im=glow(im,.52,.445,'#ffb84d',.09,.6)
    return sea(im,r,.58+0*V,'#0f2536','#1e4d63','#4f8b94','#d7e3dc',amp=.9,f=24)
def rainbow(r):
    im=ramp(V+.3*(noise(r,4)-.5),'#4b6a8a','#9db9c4','#f3dfb3'); d=dist(.5,.98)
    for k,c in enumerate(['#c8402f','#e88a2e','#f4cf4f','#5d9a58','#3a78a8','#5a4a8c']): im=mix(im,c,.85*np.exp(-((d-(.86-k*.045))/.026)**2))
    im=ridge(im,r,.76,.07,'#6f8f4e','#2e4a2c'); im=ridge(im,r,.88,.05,'#a98a45','#4a3a1e',4)
    im=line(im,[(.3,.33),(.335,.37),(.37,.32)],'#fffdf4',8); return im
def stars(r):
    t=noise(r,3); im=ramp(V*.9+.45*(t-.5),'#0a1030','#1a2c63','#3c4f8c','#c98a5c')
    for i in range(150):
        x,y=r.random(),r.random()**1.3*.7; q=r.random(); im[max(0,int(y*H)-3):int(y*H)+4,max(0,int(x*W)-3):int(x*W)+4]=C('#fff3c4') if q>.35 else C('#9fb8ee')
        if q>.88: im=glow(im,x,y,'#ffe9a0',.055,.9)
    im=ridge(im,r,.78,.05,'#a8683a','#3a2030',3); im=ridge(im,r,.9,.04,'#6d4030','#1e1424',3); return man(im,.3,.9,.2,'#150f20',.05)
def ladder(r):
    im=ramp(V+.4*(noise(r,4)-.5),'#f6e2a0','#6d7fb0','#1c2650','#0e1330'); im=rays(im,.62,-.05,'#fff2c0',14,.7,r)
    for k in range(17):
        t=k/16; y=.93-.9*t; x=.42+.2*t; w=.1*(1-t*.72); im=line(im,[(x-w,y),(x+w,y)],'#ffdf8a',max(2,int(11*(1-t*.7))),1.5,.95)
    for x,y,h in((.45,.74,.17),(.53,.47,.12),(.585,.25,.08)): im=man(im,x,y,h,'#fffaf0'); im=glow(im,x,y-h*.5,'#fff3cf',h*.55,.35)
    im=ridge(im,r,.9,.03,'#3a3350','#120f22'); return poly(im,[(.2,.9),(.35,.88),(.37,.93),(.2,.95)],'#8a5a48')
def bush(r):
    im=ramp(V*.8+.4*(noise(r,3)-.5),'#2a1a3c','#5a2c48','#8c4630'); im=ridge(im,r,.5,.18,'#4a2a48','#231428'); im=ridge(im,r,.82,.03,'#b0602e','#3c1c1c')
    im=glow(im,.6,.52,'#ff8c2a',.42,.85)
    for i in range(95):
        a=r.normal(0,.62); l=.2+.3*r.random(); x,y=.6,.84; ps=[(x,y)]
        for k in range(6): x+=math.sin(a)*l/12; y-=math.cos(a)*l/6; a+=r.normal(0,.16); ps.append((x,y))
        im=line(im,ps,['#e0381a','#ff7a1f','#ffb52e','#ffe27a','#fff6c8','#5c2a14'][int(r.integers(6))],int(r.integers(4,13)),1.5,.9)
    return man(im,.25,.88,.3,'#1b1022',.06)
def parting(r):
    im=ramp(V,'#f4d48a','#d99a5a','#8a5a48'); n=noise(r,5)
    for s in(-1,1):
        e=.5+s*(.05+.2*V**1.4)+.03*(n-.5); m=np.clip((U-e)*s*40,0,1); w=ramp(.5+.5*np.sin(V*16+ (U-e)*s*14+6*n)+.25*(noise(r,9)-.5),'#06283f','#0f5570','#2f97a0','#d8f0e6'); im=mix(im,w,m)
        im=mix(im,'#f4fbf0',.8*np.exp(-((U-e)*s*38-.6)**2))
    im=glow(im,.5,.2,'#fff3c8',.28,.8)
    for i in range(26): x=.5+r.normal(0,.03+.0*i); y=.5+.4*r.random(); x=.5+(x-.5)*(.6+y*1.6); im=man(im,x,y,.07+.11*(y-.45),['#3a2018','#6b2f20','#26304a'][i%3])
    return im
def manna(r):
    im=ramp(V+.3*(noise(r,4)-.5),'#f0c690','#eddcb8','#c99a62'); im=ridge(im,r,.42,.08,'#c88a58','#9a6440'); im=ridge(im,r,.6,.03,'#e2bd84','#a87848')
    for x in(.14,.3,.72,.88): im=poly(im,[(x-.075,.66),(x,.47),(x+.075,.66)],'#7c3c28'); im=poly(im,[(x,.47),(x+.075,.66),(x+.02,.66)],'#b0603c')
    for i in range(330): x=r.random(); y=.68+.32*r.random(); im=disc(im,x,y,'#fffaf0',.004+.009*(y-.6))
    return man(im,.5,.84,.25,'#33406a',.07)
def wheat(r):
    im=ramp(V*1.1+.3*(noise(r,4)-.5),'#6f9cb4','#cfdccb','#f4d98c'); im=glow(im,.78,.2,'#fff4c4',.24); im=ridge(im,r,.45,.05,'#8a9a5a','#c0963c'); im=mix(im,ramp(noise(r,12),'#b87a1e','#e0a830','#f6d868'),np.clip((V-.52)*30,0,1))
    im=man(im,.34,.82,.34,'#8c2f2a',.10); im=man(im,.47,.72,.24,'#3a4a6c',-.04)
    for i in range(420): x=r.random(); y=.66+.4*r.random(); h=.1+.1*r.random(); im=line(im,[(x,y),(x+.012,y-h)],['#8a5414','#f2c84a','#fbe490','#c8881e'][int(r.integers(4))],int(r.integers(2,6)),1)
    return im
def giant(r):
    im=ramp(V+.3*(noise(r,4)-.5),'#d9a24a','#e8c078','#a8603a'); im=ridge(im,r,.72,.05,'#9a5a34','#4a2820')
    im=man(im,.68,.95,.92,'#2a1c28',0,.36); im=line(im,[(.855,.98),(.84,.05)],'#4a3040',9); im=poly(im,[(.52,.45),(.6,.42),(.61,.72),(.53,.74)],'#6a3a2a')
    im=man(im,.24,.92,.28,'#f4ead0',.05); t=np.linspace(0,6.0,40); return line(im,[(.265+.045*math.cos(a),.56+.07*math.sin(a)) for a in t],'#5a2a1c',5)
def whisper(r):
    n=noise(r,4); im=ramp(.5+.5*np.sin(V*9+U*5+n*6)*.6+.2*(n-.5),'#3f5a74','#7f9aa8','#c9d3cc','#efe3c4')
    d=dist(.36,.62); im=mix(im,ramp(noise(r,8),'#17141f','#3a2c34','#5c4640'),np.clip((d-.44+.12*(noise(r,5)-.5))*14,0,1)*np.clip((.75-U)*9,0,1)); im=mix(im,ramp(noise(r,8),'#2a222c','#5c4640'),np.clip((V-.88)*40,0,1)*np.clip((.8-U)*9,0,1))
    im=glow(im,.55,.45,'#fff6dc',.28,.6); return man(im,.36,.93,.42,'#4a3a5a',.03)
def storm(r):
    d=dist(.55,.45); t=np.arctan2(V-.45,(U-.55)*2); im=ramp(.5+.5*np.sin(t*2-9*np.log(d+.08)+3*noise(r,4))*.8+.25*(noise(r,9)-.5),'#10182c','#2c4462','#6a8ba0','#d6dcd2')
    im=glow(im,.55,.45,'#fff3c6',.15); im=ridge(im,r,.88,.04,'#3a3038','#15121c'); return man(im,.2,.92,.24,'#0e0c16',-.05)
def pasture(r):
    im=ramp(V+.3*(noise(r,4)-.5),'#8fb8c8','#dfe6c6','#f6e6a8'); im=ridge(im,r,.36,.1,'#7f9a9a','#5c7f6a'); im=ridge(im,r,.5,.05,'#9fb85c','#4f7f3c'); im=ridge(im,r,.72,.04,'#7fa848','#2f5f30')
    m=np.exp(-((V-(.66+.05*np.sin(U*7)))/.045)**2); im=mix(im,ramp(noise(r,10),'#3f86a0','#a8d8d8','#f4f6e0'),m)
    for i in range(13): x=.42+.5*r.random(); y=.8+.15*r.random(); im=mix(im,'#fbf6e8',np.clip((.045-np.hypot((U-x)*1.5,V-y))*90,0,1)); im=disc(im,x+.028,y-.02,'#3a2c28',.016)
    im=man(im,.24,.92,.42,'#a84a2c'); return line(im,[(.3,.93),(.3,.5),(.315,.46),(.33,.5)],'#4a2c1a',7)
def dawnpeople(r):
    im=ramp(1-V+.35*(noise(r,4)-.5),'#f6cf72','#d9703c','#5a3058','#141536'); im=rays(im,.5,.72,'#ffe9a8',18,.6,r); im=glow(im,.5,.7,'#fff6d0',.22); im=ridge(im,r,.74,.04,'#4a2848','#14102a')
    for i in range(24): x=.5+r.normal(0,.2); y=.84+.14*r.random(); im=man(im,x,y,.17+.1*(y-.84),['#1a1430','#2c1c3c','#3c2240'][i%3],(.5-x)*.15)
    return im
def bones(r):
    im=ramp(V+.3*(noise(r,4)-.5),'#c9b48c','#a8764e','#5a3430'); im=ridge(im,r,.3,.1,'#8a5a48','#6b4038')
    for i in range(150): x=r.random(); y=.66+.34*r.random(); a=r.random()*3.14; l=.02+.04*r.random(); im=line(im,[(x,y),(x+l*math.cos(a),y+l*math.sin(a))],['#f6ecd4','#dccaa0','#fffaf0'][i%3],int(r.integers(4,10)),1)
    for i in range(20): x=.08+.84*r.random(); im=man(im,x,.8+.06*r.random(),.34*r.random()+.14,['#f0dcb4','#e0a878','#fbf2dc'][i%3])
    for k in range(8): im=line(im,[(u,.14+.05*k+.05*math.sin(u*8+k)) for u in np.linspace(0,1,40)],'#e6f0ee',7,4,.45)
    return im
def furnace(r):
    n=noise(r,5); im=ramp(.95-V*.55+.9*(n-.5)-.5*np.abs(U-.5),'#3a0d12','#a8220f','#f0641a','#ffb52e','#ffeaa0'); im=glow(im,.5,.55,'#fff6c8',.3,.8)
    for i in range(70): x=r.random(); y=1; im=line(im,[(x+.02*math.sin(k+i),1-k*.07*(.5+r.random())) for k in range(7)],['#ffce4a','#ff7a1a','#c8280f'][i%3],int(r.integers(5,14)),2,.7)
    for x in(.36,.45,.64): im=man(im,x,.84,.42,'#5a1a18')
    im=glow(im,.55,.6,'#ffffff',.15,.9); return man(im,.55,.84,.46,'#fffdf0')
def fish(r):
    im=ramp(V+.35*(noise(r,4)-.5),'#3f9aa0','#1a6078','#0c2f50','#06162e'); im=rays(im,.3,-.1,'#bfeee0',16,.6,r)
    m=np.clip((1-np.hypot((U-.58)/.33,(V-.56)/.3))*12,0,1); im=mix(im,ramp((V-.28)/.55+.25*(noise(r,8)-.5),'#2c5570','#16324c','#5a8a94','#c8dcd0'),m)
    im=poly(im,[(.28,.56),(.13,.34),(.17,.56),(.12,.8)],'#1c3f5a'); im=poly(im,[(.55,.3),(.64,.12),(.68,.33)],'#1c3f5a'); im=line(im,[(.9,.62),(.8,.66),(.7,.64)],'#081424',6)
    im=disc(im,.81,.48,'#f6eec8',.026); im=disc(im,.812,.48,'#0a1020',.013); im=glow(im,.55,.57,'#ffb84a',.17,.95); im=man(im,.55,.68,.2,'#4a1c14',.03)
    for i in range(50): im=disc(im,r.random(),r.random(),'#bfe6e0',.004+.01*r.random(),.8)
    return im
def nativity(r):
    im=ramp(V+.35*(noise(r,4)-.5),'#0c1438','#1f2f6a','#50508a','#c07a50'); im=rays(im,.62,.2,'#fff0b8',8,.95,r); im=glow(im,.62,.2,'#fffbe4',.1); im=poly(im,[(.613,.22),(.627,.22),(.621,.75)],'#fff3c0',5,.8)
    im=ridge(im,r,.72,.03,'#4a3048','#1a1228')
    for i in range(9): x=.5+.035*i; h=.06+.05*r.random(); im=poly(im,[(x,.78),(x,.78-h),(x+.033,.78-h),(x+.033,.78)],['#7a4a3c','#a8704a','#5a3438'][i%3],1.5); im=disc(im,x+.016,.75,'#ffd470',.008)
    for x in(.14,.2,.275): im=poly(im,[(x-.022,.9),(x-.014,.76),(x+.03,.76),(x+.034,.9)],'#120c1e'); im=man(im,x,.8,.13,['#a83a2c','#c8902c','#4a7a8c'][int(x*100)%3])
    return im
def sermon(r):
    im=ramp(V+.3*(noise(r,4)-.5),'#7fb0c8','#d8e4d0','#f8e2a4'); im=glow(im,.62,.28,'#fffbe0',.3); im=sea(im,r,.5,'#3a7f9a','#7fb8c0','#e8f0dc'); m=np.clip((V-(.98-.62*np.exp(-((U-.62)/.24)**2))+.02*noise(r,7))*80,0,1); im=mix(im,ramp(noise(r,8)*.6+V*.4,'#c8b850','#7f9a40','#3f6a34'),m)
    im=man(im,.62,.4,.2,'#fffaf0')
    for i in range(46): x=.62+r.normal(0,.2); y=min(1,1.04-.6*math.exp(-((x-.62)/.24)**2)+.1+.2*r.random()); im=man(im,x,y,.11,['#a84a34','#3a5478','#d8a040','#6a3a50'][i%4])
    return im
def dove(r):
    im=ramp(V+.35*(noise(r,4)-.5),'#f8e8b8','#9cc4d0','#4a86a4','#1c4a68'); im=rays(im,.5,.0,'#fffbe6',12,.95,r); im=glow(im,.5,.05,'#fffdf0',.35); im=sea(im,r,.66,'#1a4f6c','#3f8ca4','#a8d8d4','#fff6d8')
    for s in(-1,1): im=poly(im,[(.5,.3),(.5+s*.045,.2),(.5+s*.12,.19),(.5+s*.075,.28),(.5+s*.02,.36)],'#ffffff',1.5)
    im=poly(im,[(.485,.27),(.515,.27),(.505,.44),(.495,.44)],'#fffdf6',1.5); im=man(im,.5,.8,.3,'#fbf0dc'); return man(im,.39,.8,.3,'#6a3a20',.07)
def sower(r):
    im=ramp(V*1.3+.3*(noise(r,4)-.5),'#e88a3a','#f8c85a','#f6e6a0'); im=disc(im,.68,.36,'#fff6c0',.15); im=glow(im,.68,.36,'#ffe27a',.34,.7)
    p=np.arctan2(U-.66,V-.34)*26; im=mix(im,ramp(.5+.5*np.sin(p)+.3*(noise(r,10)-.5),'#2e1c3c','#6a3454','#a85a3c','#d8943c'),np.clip((V-.52)*60,0,1))
    im=man(im,.32,.9,.55,'#1f2a50',.05); im=line(im,[(.33,.52),(.41,.6)],'#1f2a50',13)
    for i in range(60): im=disc(im,.42+.2*r.random(),.58+.3*r.random(),'#fff0b0',.0065)
    return im
def tempest(r):
    n=noise(r,4); im=ramp(.5+.5*np.sin(V*10-U*7+n*7)*.7+.2*(n-.5),'#121c30','#33485e','#7f929a'); w=.55+.13*np.sin(U*9+1)+.05*np.sin(U*23)
    im=poly(im,[(.35,.55),(.66,.43),(.6,.66),(.42,.72)],'#5a2c18'); im=line(im,[(.5,.55),(.45,.12)],'#3a1c12',9); im=poly(im,[(.455,.14),(.62,.36),(.49,.48)],'#e8d8b0'); im=man(im,.55,.56,.22,'#fff3cf',-.05); im=glow(im,.55,.42,'#ffe6a0',.15,.5)
    m=np.clip((V-w+.03)*40,0,1); im=mix(im,ramp(.5+.5*np.sin((V-w)*34+5*n)+.3*(noise(r,10)-.5),'#0a2434','#175066','#4a98a0','#f0f6ec'),m); return mix(im,'#f6faf0',.85*np.exp(-((V-w)/.018)**2))
def loaves(r):
    im=ramp(noise(r,4)*.7+V*.3,'#2f5a34','#6a8c3c','#b8b04a'); 
    for i in range(170): x,y=r.random(2); im=disc(im,x,y,['#a84a34','#e0b050','#3a5478','#f0e0c0'][i%4],.018+.012*y) if dist(x,y*1.0) is not None and (abs(x-.5)>.27 or abs(y-.55)>.3) else im
    im=mix(im,'#e8d4a4',np.clip((1-np.hypot((U-.5)/.25,(V-.55)/.32))*14,0,1))
    for x,y in((.38,.5),(.46,.42),(.55,.43),(.62,.52),(.5,.56)): im=mix(im,'#8a4a1c',np.clip((1-np.hypot((U-x)/.046,(V-y)/.07))*9,0,1)); im=mix(im,'#e0a050',np.clip((1-np.hypot((U-x+.006)/.034,(V-y+.014)/.046))*6,0,1))
    for x,y in((.43,.7),(.56,.71)): im=mix(im,'#4a7a90',np.clip((1-np.hypot((U-x)/.05,(V-y)/.032))*8,0,1)); im=poly(im,[(x-.045,y),(x-.075,y-.035),(x-.075,y+.035)],'#3a6078',1.5)
    return glow(im,.5,.5,'#fff3c0',.3,.3)
def walking(r):
    im=ramp(V*1.4+.35*(noise(r,4)-.5),'#0e1838','#25406a','#5f86a0'); im=disc(im,.66,.18,'#fbf3cc',.07); im=glow(im,.66,.18,'#e6e6c0',.3,.55); im=sea(im,r,.52,'#0a1c3a','#1c4a6c','#4f8ca4',f=30); im=mix(im,'#f6efc8',.85*np.exp(-((U-.66)/(.02+.08*np.clip(V-.5,0,1)))**2)*np.clip((V-.52)*20,0,1)*(.4+.6*(np.sin(V*90+6*noise(r,8))>0)))
    im=glow(im,.66,.55,'#fff6d6',.17,.6); im=man(im,.66,.74,.36,'#fffdf2'); im=poly(im,[(.16,.68),(.38,.68),(.34,.8),(.2,.8)],'#2a1610'); im=line(im,[(.27,.68),(.27,.36)],'#2a1610',6)
    for x in(.21,.25,.3,.34): im=man(im,x,.7,.13,'#140e1a',.06)
    return im
def glory(r):
    im=ramp(dist(.5,.34)*.95+.3*(noise(r,4)-.5),'#fffdf0','#ffe28a','#e89a4a','#6a6aa0','#2a3a6c'); im=rays(im,.5,.34,'#ffffff',16,.6,r); im=mix(im,ramp(noise(r,7)+V*.3-.15,'#5a4a78','#3a3058','#1c1838'),np.clip((V-(.55+abs(U-.5)*.9+.05*noise(r,6)))*50,0,1))
    im=man(im,.5,.56,.34,'#ffffff'); im=man(im,.39,.66,.25,'#e8b868'); im=man(im,.61,.66,.25,'#d8a058')
    for x in(.3,.5,.68): im=poly(im,[(x-.05,.92),(x-.03,.83),(x+.02,.81),(x+.06,.92)],'#14102a')
    return im
def olives(r):
    im=ramp(V+.4*(noise(r,4)-.5),'#0c1a30','#1f3a50','#3a5a54'); im=disc(im,.72,.2,'#f0eecc',.08); im=glow(im,.72,.2,'#b8d0c0',.35,.6); im=ridge(im,r,.78,.03,'#2c4a40','#0c1820')
    for x,s in((.1,1.1),(.3,.8),(.88,1.15)):
        im=line(im,[(x,.86),(x+.02,.7),(x-.01,.55),(x+.03,.42)],'#1c1418',int(34*s),2); im=line(im,[(x,.6),(x-.05,.45)],'#1c1418',int(16*s),2)
        for i in range(90): a,b=r.normal(0,.055*s),r.normal(0,.085*s); im=disc(im,x+a+.01,.36+b,['#3f6a58','#6f9480','#1f4038','#a8bca0'][i%4],.022*s)
    im=poly(im,[(.5,.9),(.52,.74),(.58,.72),(.64,.9)],'#c8c4b0',2); im=disc(im,.6,.72,'#c8c4b0',.032); return poly(im,[(.62,.9),(.63,.78),(.72,.8),(.74,.9)],'#3a3c48',2)
def crosses(r):
    n=noise(r,4); im=ramp(V+.5*(n-.5),'#120a14','#3c1420','#8c2a20','#e0903c'); im=glow(im,.5,.62,'#ffc86a',.3,.8); im=ridge(im,r,.78,.05,'#2a1218','#0a060c')
    for x,y,s in((.5,.8,1),(.29,.83,.72),(.71,.83,.72)): w=int(20*s); im=line(im,[(x,y),(x,y-.64*s)],'#0c0609',w); im=line(im,[(x-.085*s,y-.47*s),(x+.085*s,y-.47*s)],'#0c0609',w)
    for x in(.4,.435,.585): im=man(im,x,.9,.16,'#1a0d14',.03)
    return im
def sunrise(r):
    im=ramp(1-V+.3*(noise(r,4)-.5),'#fff0b0','#f8b45a','#e0787a','#7088b8'); im=rays(im,.7,.55,'#fffbe0',20,.7,r); im=glow(im,.7,.55,'#fffdf0',.28); im=ridge(im,r,.72,.03,'#9a9a50','#4a5a34')
    im=mix(im,ramp(noise(r,8),'#4a3a48','#8a6a60','#c89a78'),np.clip((1-np.hypot((U-.26)/.27,(V-.82)/.52))*16,0,1)*np.clip((.9-V)*40,0,1)); im=mix(im,'#fff3c0',np.clip((1-np.hypot((U-.27)/.085,(V-.72)/.2))*12,0,1)*np.clip((.88-V)*50,0,1)); im=mix(im,ramp(noise(r,9),'#6a5450','#b08a74'),np.clip((1-np.hypot((U-.42)/.085,(V-.74)/.19))*12,0,1))
    for x in(.6,.645,.69): im=man(im,x,.93,.24,['#8c3040','#3a5080','#5a3a60'][int(x*100)%3],-.03)
    return im
def embrace(r):
    im=ramp(V+.3*(noise(r,4)-.5),'#f6c860','#f0a04a','#c8683a'); im=disc(im,.2,.26,'#fff3c0',.11); im=ridge(im,r,.46,.06,'#b86a3c','#7a7a3a'); im=mix(im,ramp(noise(r,8),'#5f7a34','#a89a40','#3f5a2c'),np.clip((V-.6)*30,0,1)); im=mix(im,'#f2d494',np.clip((.05+.3*(V-.5)-np.abs(U-.52-.16*np.sin((V-.5)*6)))*40,0,1)*np.clip((V-.5)*20,0,1))
    im=poly(im,[(.8,.58),(.8,.42),(.87,.33),(.94,.42),(.94,.58)],'#f0e0c0',2); im=poly(im,[(.78,.43),(.87,.3),(.96,.43)],'#8c3a28',2)
    im=man(im,.555,.9,.5,'#a82c24',-.07,.36); return man(im,.49,.9,.42,'#6a5a48',.09,.3)
def emmaus(r):
    im=ramp(1-V+.3*(noise(r,4)-.5),'#f8d070','#ee8a40','#b04a58','#3c3468'); im=disc(im,.5,.55,'#fff6c8',.13); im=glow(im,.5,.55,'#ffe08a',.36,.6); im=ridge(im,r,.62,.05,'#6a3a50','#2a1c38'); im=mix(im,'#eeb468',np.clip((.02+.5*(V-.6)-np.abs(U-.5))*40,0,1)*np.clip((V-.6)*40,0,1))
    im=man(im,.44,.93,.36,'#2a2048'); im=man(im,.57,.93,.36,'#4a2438'); im=glow(im,.505,.75,'#fff3c0',.16,.6); return man(im,.505,.91,.39,'#fff8e4')
def shore(r):
    im=ramp(V*1.5+.3*(noise(r,4)-.5),'#6fa0c0','#f0c0a8','#fbe4a8'); im=glow(im,.35,.42,'#fffbe0',.25); im=sea(im,r,.44,'#3a80a0','#86c0c8','#f8e8c0'); m=np.clip((V-(1.02-.5*U**1.3)+.03*noise(r,6))*40,0,1); im=mix(im,ramp(noise(r,9),'#c89a5c','#ecd09a','#f8e8c4'),m)
    im=poly(im,[(.12,.58),(.36,.58),(.32,.68),(.17,.68)],'#5a3020'); 
    for x in(.18,.24,.3): im=man(im,x,.6,.14,'#2c2438')
    im=glow(im,.68,.84,'#ff8c2c',.11); im=disc(im,.68,.85,'#ffd860',.03); return man(im,.78,.88,.42,'#fffaf0',-.05)
def pentecost(r):
    im=ramp(V+.4*(noise(r,4)-.5),'#ffd870','#e8702c','#8c2030','#2c1030'); im=rays(im,.5,-.05,'#fff3b8',16,.9,r); 
    for i in range(12):
        x=.1+.073*i; y=.96+.02*(i%2); im=man(im,x,y,.38,['#2a1838','#5a1c34','#1c2850','#6a3020'][i%4]); f=.5+.03*(i%3)
        im=glow(im,x,f,'#ffb030',.075,.8); im=poly(im,[(x-.014,f+.03),(x-.009,f-.03),(x+.004,f-.1),(x+.011,f-.02),(x+.014,f+.03)],'#fff0a0',2)
    return im
def city(r):
    im=ramp(dist(.5,.5)*.9+.3*(noise(r,4)-.5),'#fffdf0','#ffe49a','#f0b070','#8aa8d0','#4a70a8'); im=rays(im,.5,.5,'#ffffff',20,.6,r)
    for i in range(34): x=.2+.6*r.random(); h=(.1+.32*r.random())*math.exp(-((x-.5)/.2)**2)+.06; w=.014+.02*r.random(); im=poly(im,[(x-w,.72),(x-w,.72-h),(x,.68-h-.03),(x+w,.72-h),(x+w,.72)],['#f6c04a','#fff0c0','#e88a5a','#7ab8b0','#c87a9a','#fbe08a'][i%6],1.5,.9)
    im=ridge(im,r,.74,.02,'#a8c070','#4f8a5c'); im=mix(im,ramp(noise(r,10),'#5ab0c8','#c8f0ec','#ffffff'),np.clip((.015+.28*(V-.7)-np.abs(U-.5-.04*np.sin(V*14)))*50,0,1)*np.clip((V-.71)*50,0,1))
    for x in(.3,.7): im=line(im,[(x,.9),(x,.72)],'#6a4a30',12); 
    for i in range(120): s=(.3,.7)[i%2]; im=disc(im,s+r.normal(0,.03),.64+r.normal(0,.05),['#4f9a50','#8ac060','#2f7040','#f0d060'][i%4],.018)
    return im

def cover(r):  # 목차 머리 그림(세로)
    im=ramp(V*.95+.45*(noise(r,3)-.5),'#0c3b34','#1c6a58','#5fa58a','#d9c98a'); im=rays(im,.5,.1,'#fff4c0',12,.9,r); im=glow(im,.5,.12,'#fffbe2',.24)
    im=line(im,[(.5,.05),(.5,.36)],'#fffdf0',15,2); im=line(im,[(.4,.145),(.6,.145)],'#fffdf0',15,2)
    im=ridge(im,r,.66,.05,'#4f8a5c','#123a34',3); im=glow(im,.5,.72,'#ffe7a0',.24,.8)
    for s in(-1,1):
        im=poly(im,[(.5,.95),(.5+s*.43,.89),(.5+s*.43,.73),(.5,.79)],'#6a3420',2)
        im=poly(im,[(.5,.91),(.5+s*.14,.86),(.5+s*.4,.865),(.5+s*.385,.69),(.5+s*.15,.68),(.5,.74)],'#fbf0cc' if s<0 else '#f0dca4',2)
        for k in range(5): im=line(im,[(.5+s*.05,.765+.027*k),(.5+s*.16,.725+.027*k),(.5+s*.35,.73+.027*k)],'#a8804c',4,1.2,.75)
    return line(im,[(.5,.74),(.5,.92)],'#7a4a2c',5)

# ---------- 붓질 ----------
def brushes(r,L,B,n=5,ang=36):
    """결이 있는 붓자국 모양을 각도마다 미리 만든다"""
    S=int(L*1.3)|1; c=S/2; out=[]
    gy,gx=np.mgrid[0:S,0:S].astype(np.float32)
    for k in range(n):
        hair=np.interp(np.linspace(0,1,256),np.linspace(0,1,max(5,B//2)),r.random(max(5,B//2))).astype(np.float32); bend=r.normal(0,.22); row=[]
        for a in range(ang):
            t=math.pi*2*a/ang; x=(gx-c)*math.cos(t)+(gy-c)*math.sin(t); y=-(gx-c)*math.sin(t)+(gy-c)*math.cos(t)+bend*((gx-c)**2+(gy-c)**2)/L
            v=y/B+.5; u=x/L+.5; h=hair[np.clip(v*255,0,255).astype(int)]
            al=np.clip(np.minimum(v,1-v)*B*.6,0,1)*np.clip(u*L*.25,0,1)*np.clip((1-u+.3*(h-.5))*6,0,1); al*=np.clip(.72+.5*h-.35*np.clip(u-.5,0,1),0,1)
            ht=(.35+.65*h)*(1+.7*np.exp(-((v-.06)/.07)**2)+.7*np.exp(-((v-.94)/.07)**2)+.5*np.exp(-((u-.93)/.05)**2))
            row.append((al.astype(np.float32)[...,None],ht.astype(np.float32)[...,None]))
        out.append(row)
    return out
def paint(g,r):
    cv=cv2.GaussianBlur(g,(0,0),30)*.75+C('#6a4a38')*.25; ht=np.full((H,W,1),.3,np.float32)
    swirl=noise(r,3,2)*math.pi*2.2
    for L,B,sig,dens,thr in((170,46,12,2.6,0),(95,26,6,2.8,0),(52,14,2.6,3.0,9),(28,8,1.2,3.0,17)):
        ref=cv2.GaussianBlur(g,(0,0),sig); gray=cv2.GaussianBlur(ref.mean(2),(0,0),sig); gx=cv2.Sobel(gray,cv2.CV_32F,1,0); gy=cv2.Sobel(gray,cv2.CV_32F,0,1)
        # 경계가 뚜렷하면 경계를 따라, 아니면 소용돌이를 따라 붓을 움직인다
        k=np.clip(np.hypot(gx,gy)/6,0,1); th=np.arctan2(gx,-gy); fx=k*np.cos(th)+(1-k)*np.cos(swirl)*.7; fy=k*np.sin(th)+(1-k)*np.sin(swirl)*.7; ang=np.arctan2(fy,fx)
        br=brushes(r,L,B); S=br[0][0][0].shape[0]; n=int(W*H/(L*B)*dens*2.2); err=np.abs(cv-ref).mean(2) if thr else None
        X=r.integers(0,W,n); Y=r.integers(0,H,n)
        for x,y in zip(X,Y):
            if thr and err[y,x]<thr: continue
            a=int(round((ang[y,x]+r.normal(0,.18))/(2*math.pi)*36))%36; al,h=br[int(r.integers(len(br)))][a]
            x0,y0=x-S//2,y-S//2; X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(W,x0+S),min(H,y0+S); sl=np.s_[Y0-y0:Y1-y0,X0-x0:X1-x0]; A=al[sl]
            col=ref[y,x]*(1+r.normal(0,.055))+r.normal(0,5.5,3); 
            cv[Y0:Y1,X0:X1]+=(col*(.93+.14*h[sl])-cv[Y0:Y1,X0:X1])*A*.93; ht[Y0:Y1,X0:X1]+=(h[sl]*(.55+B/70)-ht[Y0:Y1,X0:X1])*A
    h=ht[...,0]+.05*r.random((H,W)).astype(np.float32); h=cv2.GaussianBlur(h,(0,0),.8); dx=cv2.Sobel(h,cv2.CV_32F,1,0); dy=cv2.Sobel(h,cv2.CV_32F,0,1)
    nz=1/np.sqrt(1+(dx*1.1)**2+(dy*1.1)**2); lit=(-dx*1.1*-.5-dy*1.1*-.6)*nz*-1; lit=(dx*.5+dy*.62)*nz
    weave=.012*np.sin(xx*1.9)*np.sin(yy*1.9)
    o=cv*(1+.30*np.clip(lit,-1,1)+weave)[...,None]+ (70*np.clip(lit-.45,0,1)**1.5)[...,None]
    m=o.mean(2,keepdims=True); return np.clip(m+(o-m)*1.12,0,255).astype(np.uint8)
SCENES='creation flood rainbow stars ladder bush parting manna wheat giant whisper storm pasture dawnpeople bones furnace fish nativity sermon dove sower tempest loaves walking glory olives crosses sunrise embrace emmaus shore pentecost city cover'.split()
def run(n):
    global W,H,ASP,xx,yy,U,V
    W,H=(816,900) if n=='cover' else (1280,640); ASP=W/H; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); U,V=xx/W,yy/H
    r=np.random.default_rng(zlib.crc32(n.encode())); im=paint(globals()[n](r).astype(np.float32),r)
    cv2.imwrite(os.path.join(OUT,n+'.webp'),im[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,80]); return n
if __name__=='__main__':
    from multiprocessing import Pool
    cv2.setNumThreads(1); os.makedirs(OUT,exist_ok=True)
    with Pool(4) as p:
        for n in p.imap_unordered(run,sys.argv[1:] or SCENES): print(n,flush=True)
