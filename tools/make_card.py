import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SERIF="/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SANS="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
S=2; W=H=1080
# (배경, 글자진한색, 잎색들, 줄기색, 해 색)
PAL=[
 ((247,242,230),(47,72,52),[(104,152,96),(138,176,110),(86,130,90)],(110,80,56),(240,214,160)),
 ((238,244,236),(40,70,60),[(92,150,120),(130,184,140),(70,124,104)],(104,78,60),(214,232,200)),
 ((250,238,230),(88,52,44),[(196,120,92),(224,160,110),(168,96,80)],(98,70,54),(246,212,180)),
 ((234,240,246),(38,58,84),[(98,138,176),(140,172,200),(74,110,150)],(96,76,62),(206,224,242)),
 ((245,238,244),(70,50,84),[(150,116,170),(184,150,196),(122,90,148)],(100,76,64),(232,214,238)),
]
def font(p,sz,i=2): return ImageFont.truetype(p,sz*S,index=i)
def tree(d,rnd,pal,cx,base,scale):
    bg,ink,leaves,trunk,_=pal
    def branch(x,y,ang,ln,wd,depth):
        x2=x+math.cos(ang)*ln; y2=y-math.sin(ang)*ln
        d.line((x*S,y*S,x2*S,y2*S),fill=trunk,width=max(2,int(wd*S)))
        if depth==0:
            for _ in range(7):
                a=rnd.uniform(0,6.28); r=rnd.uniform(0,30*scale)
                lx=x2+math.cos(a)*r; ly=y2+math.sin(a)*r; lr=rnd.uniform(11,20)*scale
                c=rnd.choice(leaves)
                d.ellipse(((lx-lr)*S,(ly-lr)*S,(lx+lr)*S,(ly+lr)*S),fill=c)
            return
        for da,f in ((-0.5,0.72),(0.5,0.72),(rnd.uniform(-.15,.15),0.6)):
            branch(x2,y2,ang+da+rnd.uniform(-.12,.12),ln*f,wd*0.68,depth-1)
    branch(cx,base,math.pi/2,120*scale,14*scale,5)
def card(word,q,path,idx=0):
    pal=PAL[idx%len(PAL)]; bg,ink,leaves,trunk,sun=pal
    rnd=random.Random(hash(word)%1000+idx)
    img=Image.new("RGB",(W*S,H*S),bg); d=ImageDraw.Draw(img)
    # 해(큰 동그라미)
    d.ellipse((540*S-230*S,780*S-230*S,540*S+230*S,780*S+230*S),fill=sun)
    # 땅
    d.ellipse((140*S,930*S,940*S,1010*S),fill=tuple(int(c*0.93) for c in bg))
    tree(d,rnd,pal,540,965,1.0)
    # 종이 느낌
    px=img.load()
    # 글자
    def T(xy,t,f,fill): d.text((xy[0]*S,xy[1]*S),t,font=f,fill=fill,anchor="mm")
    T((540,92),"오늘의 단어",font(SANS,34),tuple(int(c*0.6+bg[i]*0.4) for i,c in enumerate(ink)))
    d.line((500*S,132*S,580*S,132*S),fill=ink,width=3*S)
    T((540,262),word,font(SERIF,200 if len(word)<=3 else 150),ink)
    qf=font(SANS,54 if len(q)<=17 else 46)
    T((540,442),q,qf,tuple(int(c*0.8) for c in ink))
    T((540,1035),"한 줄 나무  ·  한 줄이면 충분해요",font(SANS,30),tuple(int(c*0.5+bg[i]*0.5) for i,c in enumerate(ink)))
    img=img.resize((W,H),Image.LANCZOS); img.save(path)
if __name__=="__main__":
    card("감사","오늘 고마웠던 사람은 누구인가요?","cards/v2_감사.png",0)
    card("엄마","엄마가 자주 하시던 말이 있나요?","cards/v2_엄마.png",2)
    card("내일","내일의 나에게 한마디.","cards/v2_내일.png",3)
