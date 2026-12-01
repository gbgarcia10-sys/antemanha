import subprocess, math, os, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
OUT='/home/claude/video2/'
F='/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/'
serif=lambda s,st='Regular': ImageFont.truetype(F+f'CrimsonText-{st}.ttf',s)
sans=lambda s,st='Bold': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{st}.otf',s)
ACC=(242,167,126); WHITE=(246,239,230); SOFT=(200,190,178); NIGHT=(14,18,28)
ease=lambda x: 0 if x<=0 else 1 if x>=1 else (1-math.cos(math.pi*x))/2
def eout(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x): x=max(0,min(1,x)); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def fade(t,a,d=0.4,out=None,od=0.4):
    v=ease((t-a)/d)
    if out is not None: v*=1-ease((t-out)/od)
    return v
def ss(w,h,draw,k=3):
    """desenha com supersampling e reduz (bordas suaves)"""
    im=Image.new('RGBA',(w*k,h*k),(0,0,0,0)); d=ImageDraw.Draw(im); draw(d,k); return im.resize((w,h),Image.LANCZOS)
def paste(img,asset,cx,cy,alpha=1.0,scale=1.0,rot=0):
    a=asset
    if scale!=1.0: a=a.resize((max(1,int(a.width*scale)),max(1,int(a.height*scale))),Image.LANCZOS)
    if rot: a=a.rotate(rot,resample=Image.BICUBIC,expand=True)
    if alpha<1:
        a=a.copy(); al=a.getchannel('A').point(lambda v:int(v*alpha)); a.putalpha(al)
    img.alpha_composite(a,(int(cx-a.width/2),int(cy-a.height/2)))
def txt(img,s,font,x,y,fill,alpha=1,anchor='mm',stroke=0,sf=(0,0,0)):
    if alpha<=0: return
    lay=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.text((x,y),s,font=font,fill=fill+(int(255*alpha),),anchor=anchor,stroke_width=stroke,stroke_fill=sf+(int(255*alpha),))
    img.alpha_composite(lay)

random.seed(7)
# ---------- cenário: céu e cidade ----------
def sky():
    im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        k=y/H; c=tuple(int(a+(b-a)*k) for a,b in zip((10,14,26),(48,34,40)))
        d.line([(0,y),(W,y)],fill=c)
    g=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(g).ellipse((W*0.15,H*0.42,W*0.85,H*0.72),fill=(242,140,90,70))
    im=Image.alpha_composite(im.convert('RGBA'),g.filter(ImageFilter.GaussianBlur(120)))
    return im
SKY=sky()
def skyline(width,height,base,col,win,seed,minh,maxh):
    r=random.Random(seed); k=2
    im=Image.new('RGBA',(width*k,height*k),(0,0,0,0)); d=ImageDraw.Draw(im); x=0
    while x<width:
        bw=r.randint(90,220); bh=r.randint(minh,maxh)
        d.rectangle((x*k,(base-bh)*k,(x+bw)*k,height*k),fill=col)
        for wy in range(base-bh+24,height-20,46):
            for wx in range(x+16,x+bw-24,38):
                if r.random()<win: d.rectangle((wx*k,wy*k,(wx+14)*k,(wy+20)*k),fill=(255,205,140,int(r.uniform(90,220))))
        x+=bw+r.randint(4,18)
    return im.resize((width,height),Image.LANCZOS)
FAR=skyline(3200,1500,1500,(30,32,46,255),0.18,1,500,1100)
NEAR=skyline(3600,1300,1300,(16,17,26,255),0.22,2,350,900)
def street(img,t,speed=1.0):
    img.alpha_composite(SKY)
    ox=int((t*40*speed)%1000); img.alpha_composite(FAR.crop((ox,0,ox+W,1500)),(0,150))
    ox2=int((t*90*speed)%1200); img.alpha_composite(NEAR.crop((ox2,0,ox2+W,1300)),(0,520))
    d=ImageDraw.Draw(img); d.rectangle((0,1820,W,H),fill=(10,10,16))
# ---------- personagem: Isabela (silhueta com a lata azul) ----------
def isabela(t,walk=True):
    w,h=260,560; k=3
    ph=math.sin(t*7.5) if walk else 0
    def dr(d,k):
        c=(8,8,12,255)
        d.ellipse((100*k,20*k,160*k,84*k),fill=c)                       # cabeça
        d.polygon([(118*k,80*k),(142*k,80*k),(146*k,98*k),(114*k,98*k)],fill=c)
        d.polygon([(86*k,100*k),(174*k,100*k),(196*k,360*k),(64*k,360*k)],fill=c)  # casaco
        for s,sgn in ((1,1),(-1,-1)):
            a=ph*0.45*sgn; lx=130; ly=350
            x2=lx+math.sin(a)*170; y2=ly+math.cos(a)*170
            d.line([(lx*k,ly*k),(x2*k,y2*k)],fill=c,width=26*k)
        d.rounded_rectangle((150*k,250*k,222*k,320*k),radius=8*k,fill=(58,104,170,255))   # lata azul
        d.rectangle((146*k,244*k,226*k,258*k),fill=(80,130,200,255))
    return ss(w,h,dr)
def bus():
    def dr(d,k):
        d.rounded_rectangle((0,40*k,760*k,330*k),radius=30*k,fill=(40,44,58,255))
        for i in range(6): d.rounded_rectangle(((40+i*115)*k,80*k,(130+i*115)*k,170*k),radius=8*k,fill=(255,200,130,150))
        for x in (150,600): d.ellipse(((x-55)*k,280*k,(x+55)*k,390*k),fill=(10,10,14,255))
        d.rectangle((0,230*k,760*k,244*k),fill=(242,167,126,200))
    return ss(760,400,dr)
BUS=bus()
def tin():
    def dr(d,k):
        d.rounded_rectangle((20*k,60*k,380*k,330*k),radius=30*k,fill=(52,98,168,255))
        d.rounded_rectangle((8*k,40*k,392*k,96*k),radius=20*k,fill=(80,132,204,255))
        d.line([(70*k,62*k),(140*k,88*k)],fill=(40,80,140,255),width=6*k)   # tampa amassada
        d.ellipse((150*k,150*k,250*k,250*k),outline=(200,220,250,180),width=6*k)
    return ss(400,360,dr)
TIN=tin()
# ---------- pão na chapa ----------
def bread():
    def dr(d,k):
        d.ellipse((0,190*k,520*k,280*k),fill=(235,232,226,255))          # prato
        d.ellipse((60*k,60*k,460*k,240*k),fill=(196,132,62,255))
        d.ellipse((80*k,70*k,440*k,200*k),fill=(222,160,84,255))
        for x in (170,250,330): d.arc(((x-40)*k,90*k,(x+40)*k,170*k),200,330,fill=(150,95,40,255),width=8*k)
        d.rectangle((90*k,140*k,430*k,150*k),fill=(250,230,170,200))     # manteiga
    return ss(520,290,dr)
BREAD=bread()
def tag(val,col):
    def dr(d,k):
        d.line([(160*k,0),(160*k,60*k)],fill=(200,190,178,255),width=4*k)
        d.rounded_rectangle((20*k,56*k,300*k,210*k),radius=20*k,fill=(246,239,230,255))
        d.ellipse((150*k,70*k,170*k,90*k),fill=(14,18,28,255))
    im=ss(320,220,dr); dd=ImageDraw.Draw(im)
    dd.text((160,140),f'R$ {val}',font=serif(96,'Bold'),fill=col,anchor='mm'); return im
TAG8=tag(8,(30,30,36)); TAG9=tag(9,(200,90,40))
# ---------- relógio ----------
def clockface(r=300):
    def dr(d,k):
        d.ellipse((0,0,2*r*k,2*r*k),fill=(246,239,230,255),outline=(60,50,44,255),width=14*k)
        for i in range(60):
            a=i/60*2*math.pi; l=34 if i%5==0 else 14; wdt=8 if i%5==0 else 3
            x1=r+math.sin(a)*(r-28); y1=r-math.cos(a)*(r-28); x2=r+math.sin(a)*(r-28-l); y2=r-math.cos(a)*(r-28-l)
            d.line([(x1*k,y1*k),(x2*k,y2*k)],fill=(40,36,34,255),width=wdt*k)
    return ss(2*r,2*r,dr)
CLOCK=clockface()
def hand(length,width,col):
    def dr(d,k):
        d.rounded_rectangle(((40-width/2)*k,0,(40+width/2)*k,length*k),radius=width/2*k,fill=col)
    im=ss(80,length*2,dr); return im   # metade de baixo vazia: gira no centro
HOUR=hand(170,22,(30,28,30,255)); MIN=hand(250,12,(30,28,30,255))
def draw_clock(img,cx,cy,hours,alpha=1,scale=1):
    paste(img,CLOCK,cx,cy,alpha,scale)
    paste(img,HOUR,cx,cy,alpha,scale,rot=-(hours%12)/12*360)
    paste(img,MIN,cx,cy,alpha,scale,rot=-(hours%1)*360)
    d=ImageDraw.Draw(img); rr=14*scale; d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=(200,90,40,int(255*alpha)))
# ---------- dinheiro ----------
def note():
    def dr(d,k):
        d.rounded_rectangle((0,0,420*k,200*k),radius=18*k,fill=(120,150,120,255),outline=(70,100,80,255),width=6*k)
        d.ellipse((260*k,40*k,380*k,160*k),outline=(80,110,90,255),width=6*k)
    im=ss(420,200,dr); ImageDraw.Draw(im).text((120,100),'R$',font=serif(90,'Bold'),fill=(60,85,70),anchor='mm'); return im
NOTE=note()
def coin(r=150):
    def dr(d,k):
        d.ellipse((0,0,2*r*k,2*r*k),fill=(214,170,80,255)); d.ellipse((16*k,16*k,(2*r-16)*k,(2*r-16)*k),outline=(170,130,50,255),width=6*k)
    im=ss(2*r,2*r,dr); ImageDraw.Draw(im).text((r,r),'R$1',font=serif(int(r*0.75),'Bold'),fill=(140,100,30),anchor='mm'); return im
COIN=coin()
# ---------- oficina de relógios ----------
def workshop_bg():
    im=Image.new('RGBA',(W,H),(22,16,14,255)); d=ImageDraw.Draw(im)
    for y in range(H): d.line([(0,y),(W,y)],fill=(int(26+14*y/H),int(18+8*y/H),int(16+6*y/H),255))
    g=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(g).ellipse((W*0.2,H*0.45,W*0.8,H*0.8),fill=(255,180,100,90))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(110)))
    d=ImageDraw.Draw(im); d.rectangle((0,1300,W,1340),fill=(60,40,28,255)); d.rectangle((0,1340,W,H),fill=(30,20,16,255))
    return im
WS=workshop_bg()
SMALLCLOCK=clockface(70)
SHAND=hand(40,8,(30,28,30,255)); SMIN=hand(58,5,(30,28,30,255))
def man():
    def dr(d,k):
        c=(6,5,6,255)
        d.ellipse((130*k,0,210*k,86*k),fill=c); d.polygon([(70*k,100*k),(270*k,100*k),(300*k,420*k),(40*k,420*k)],fill=c)
        d.rectangle((0,330*k,340*k,360*k),fill=(80,52,34,255))  # mesa
    return ss(340,440,dr)
MAN=man()
COVER=Image.open('/home/claude/livro/capa.jpg').convert('RGBA').resize((600,804),Image.LANCZOS)

# ---------- narração e legendas ----------
TEXTS=["Por que o mesmo pão custa mais caro à tarde do que de manhã?",
 "Isabela chega a São Paulo com vinte e três anos, uma lata de biscoito com as economias da mãe e noventa dias para salvar a casa da família.",
 "Às oito da manhã, o pão na chapa custa oito reais. Às quatro da tarde, nove. O pão é o mesmo.",
 "O que mudou foi o dinheiro. Quando se cria dinheiro mais rápido do que se produz pão, cada real compra um pouco menos. E ninguém avisa.",
 "Isabela vai descobrir quem ganha com isso, e conhecer um homem que conserta relógios de madrugada e guarda um segredo que vale mais do que qualquer moeda.",
 "Antemanhã. O livro completo é grátis. O link está na tela."]
WPS=2.75
words=[]; SEGS=[]; t=0.4
for s in TEXTS:
    SEGS.append((t,s))
    for w in s.split():
        dur=(0.16+0.05*len(w))*(2.75/WPS)
        pause=0.28 if w[-1] in '.?' else 0.12 if w[-1]==',' else 0
        words.append([w,t,t+dur]); t+=dur+pause
    t+=0.35
END=t+2.2
# agrupa em blocos de legenda (até 3 palavras / 20 caracteres, quebra em pontuação)
chunks=[]; cur=[]
for w in words:
    cur.append(w)
    if len(cur)>=3 or sum(len(x[0])+1 for x in cur)>18 or w[0][-1] in '.?,':
        chunks.append(cur); cur=[]
if cur: chunks.append(cur)
CAPF=sans(74,'ExtraBold')
def captions(img,T):
    for ch in chunks:
        a,b=ch[0][1],ch[-1][2]+0.15
        if a-0.05<=T<b:
            line=' '.join(w[0] for w in ch)
            lay=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
            tw=d.textlength(line,font=CAPF); x=W/2-tw/2; y=1460
            pop=back((T-a)/0.18); sc=0.85+0.15*pop
            for w in ch:
                nx=ch[ch.index(w)+1][1] if ch.index(w)+1<len(ch) else w[2]+0.3
                col=ACC if w[1]<=T<nx else WHITE
                d.text((x,y),w[0],font=CAPF,fill=col,stroke_width=8,stroke_fill=(0,0,0),anchor='lm')
                x+=d.textlength(w[0]+' ',font=CAPF)
            if sc<0.999:
                lay=lay.resize((int(W*sc),int(H*sc)),Image.BILINEAR); big=Image.new('RGBA',img.size,(0,0,0,0)); big.alpha_composite(lay,(int((W-lay.width)/2),int(1460-1460*sc))); lay=big
            img.alpha_composite(lay); return

# ---------- cenas ----------
def sc1(img,t,T):   # gancho
    street(img,T,0.3)
    paste(img,BREAD,W/2,820+math.sin(t*2)*8,fade(t,0.1,0.4),0.9+0.1*eout(t/0.6))
    sw=math.sin(t*3.2)*6*(1-min(1,t/4))
    paste(img,TAG8,W/2+170,600,fade(t,0.6,0.3,3.6,0.3),1,rot=sw)
    paste(img,TAG9,W/2+170,600,fade(t,3.6,0.3),1,rot=sw)
    txt(img,'?',serif(300,'Bold'),W/2-260,520,ACC,fade(t,1.2,0.4)*(0.6+0.4*abs(math.sin(t*3))))
def sc2(img,t,T):   # Isabela chega
    street(img,T,1.0)
    bx=W+400-eout(t/2.2)*900
    paste(img,BUS,bx,1600,1-fade(t,2.4,0.6))
    paste(img,isabela(T),W/2-20,1530,fade(t,1.4,0.6),1.0)
    a=fade(t,3.0,0.5)
    paste(img,TIN,W/2,650,a,0.8+0.2*back((t-3.0)/0.5))
    txt(img,'R$ 3.800',serif(110,'Bold'),W/2,880,WHITE,fade(t,4.0,0.4),stroke=4,sf=NIGHT)
    n=int(90-min(1,max(0,(t-6.0)/2.5))*0)  # 90 dias fixo, aparece
    txt(img,'90 dias',serif(150,'Bold'),W/2,1040,ACC,fade(t,6.6,0.4),stroke=4,sf=NIGHT)
    txt(img,'para salvar a casa',serif(64,'Italic'),W/2,1140,SOFT,fade(t,7.2,0.4),stroke=3,sf=NIGHT)
def sc3(img,t,T):   # 8h -> 16h
    img.alpha_composite(SKY); img.alpha_composite(FAR.crop((300,0,300+W,1500)),(0,150))
    h=8+eout((t-2.8)/2.2)*8
    draw_clock(img,W/2,520,h,fade(t,0,0.4))
    paste(img,BREAD,W/2,1080,1,0.9)
    tg=TAG9 if t>5.1 else TAG8
    paste(img,tg,W/2+230,940,1,0.9,rot=math.sin(t*5)*4 if 5.1<t<6 else 0)
    txt(img,'8h' if h<12 else ('16h' if h>=15.9 else f'{int(h)}h'),sans(64,'Bold'),W/2,880,SOFT)
def sc4(img,t,T):   # o que mudou: dinheiro
    img.alpha_composite(SKY)
    # notas se multiplicando
    n=int(min(14,max(0,(t-1.8)*3.2)))
    r=random.Random(3)
    for i in range(n):
        x=r.randint(120,W-120); y=r.randint(260,820); rot=r.uniform(-25,25)
        paste(img,NOTE,x,y+ (1-eout((t-1.8-i/3.2)/0.5))*-200,0.95,0.55,rot)
    # moeda encolhe
    s=1.0-0.55*ease((t-3.0)/5.0)
    paste(img,COIN,W/2-200,1080,fade(t,0.6,0.4),s)
    paste(img,BREAD,W/2+190,1100,fade(t,0.8,0.4),0.75)
    txt(img,'=',serif(140,'Bold'),W/2,1090,WHITE,fade(t,1.0,0.4))
    txt(img,'cada real compra menos',serif(66,'Italic'),W/2,1290,ACC,fade(t,8.0,0.5),stroke=3,sf=NIGHT)
def sc5(img,t,T):   # o homem dos relógios
    img.alpha_composite(WS)
    for i in range(12):
        cx=150+(i%4)*260; cy=260+(i//4)*230
        if i==11:
            d=ImageDraw.Draw(img); d.ellipse((cx-70,cy-70,cx+70,cy+70),outline=(120,90,70,255),width=4); continue   # nicho vazio
        a=fade(t,0.2+i*0.12,0.4)
        paste(img,SMALLCLOCK,cx,cy,a)
        tick=math.floor(T*1)+i*7
        paste(img,SHAND,cx,cy,a,rot=-(i*37%360)); paste(img,SMIN,cx,cy,a,rot=-(tick*6))
    paste(img,MAN,W/2,1130,fade(t,1.6,0.8))
    lamp=0.55+0.1*math.sin(t*5)
    g=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(g).ellipse((W/2-120,980,W/2+120,1160),fill=(255,200,120,int(90*lamp))); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
    txt(img,'um segredo que vale mais',serif(64,'Italic'),W/2,1260,WHITE,fade(t,8.0,0.5),stroke=3,sf=NIGHT)
    txt(img,'do que qualquer moeda',serif(64,'Italic'),W/2,1330,ACC,fade(t,8.4,0.5),stroke=3,sf=NIGHT)
def sc6(img,t,T):   # chamada final
    img.alpha_composite(SKY)
    a=fade(t,0,0.6)
    sh=Image.new('RGBA',(700,900),(0,0,0,0)); ImageDraw.Draw(sh).rectangle((50,50,650,850),fill=(0,0,0,170)); sh=sh.filter(ImageFilter.GaussianBlur(24))
    y=640-(1-eout(t/0.8))*80
    paste(img,sh,W/2,y+20,a); paste(img,COVER,W/2,y,a,0.9+0.1*eout(t/0.8))
    txt(img,'LIVRO COMPLETO GRÁTIS',sans(46,'Bold'),W/2,1120,ACC,fade(t,1.2,0.4))
    pul=1+0.04*math.sin(t*4) if t>2 else 1
    txt(img,'antemanha.pages.dev/tiktok',sans(int(54*pul),'ExtraBold'),W/2,1200,WHITE,fade(t,1.5,0.4),stroke=4,sf=NIGHT)

_st=[x[0] for x in SEGS]+[END]; _st[0]=0
SCENES=[(n,f,round(_st[i+1]-_st[i],2)) for i,(n,f) in enumerate([('c1',sc1),('c2',sc2),('c3',sc3),('c4',sc4),('c5',sc5),('c6',sc6)])]
def render(names=None, preview=None):
    T0=0
    for name,fn,dur in SCENES:
        if preview is not None:
            for pt in preview.get(name,[]):
                img=Image.new('RGBA',(W,H),NIGHT+(255,)); fn(img,pt,T0+pt); captions(img,T0+pt); img.convert('RGB').save(OUT+f'pv_{name}_{pt}.jpg',quality=85)
            T0+=dur; continue
        if names and name not in names: T0+=dur; continue
        tmp=OUT+name+'.tmp.mp4'
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
        n=int(round(dur*FPS))
        for i in range(n):
            t=i/FPS; img=Image.new('RGBA',(W,H),NIGHT+(255,)); fn(img,t,T0+t); captions(img,T0+t)
            if i<6 and name!='c1': img=Image.blend(Image.new('RGBA',(W,H),NIGHT+(255,)),img,i/6)   # entrada suave
            p.stdin.write(img.convert('RGB').tobytes())
        p.stdin.close(); assert p.wait()==0; os.replace(tmp,OUT+name+'.mp4'); T0+=dur
if __name__=='__main__':
    if sys.argv[1:2]==['preview']:
        render(preview={'c1':[2.0,4.2],'c2':[1.0,7.8],'c3':[1.5,6.0],'c4':[6.5],'c5':[7.5],'c6':[3.0]})
    else:
        render(sys.argv[1:] or None)
        open(OUT+'list.txt','w').write(''.join(f"file '{n}.mp4'\n" for n,_,_ in SCENES))
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',OUT+'list.txt','-c','copy',OUT+'out.mp4'],check=True)
    print('total', sum(d for _,_,d in SCENES), 'last word ends', words[-1][2])
