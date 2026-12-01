import subprocess, math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
F='/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/'
serif=lambda s,st='Regular': ImageFont.truetype(F+f'CrimsonText-{st}.ttf',s)
sans=lambda s,st='Medium': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{st}.otf',s)
ACC=(242,167,126); WHITE=(246,239,230); SOFT=(200,190,178)
cover=Image.open('/home/claude/livro/capa.jpg').convert('RGB')
# fundo: recorte da capa em 9:16, escurecido e desfocado, maior para o zoom lento
cw,ch=cover.size; bw=int(ch*9/16); bx=(cw-bw)//2
bg=cover.crop((bx+int(bw*0.08),int(ch*0.30),bx+int(bw*0.92),int(ch*0.86))).resize((int(W*1.15),int(H*1.15)),Image.LANCZOS)
bg=bg.filter(ImageFilter.GaussianBlur(14)); bg=ImageEnhance.Brightness(bg).enhance(0.38)
def background(t,total):
    z=1.0+0.12*(t/total)  # zoom lento
    w,h=int(W*1.15/z*1.0),int(H*1.15/z*1.0)
    s=bg.size[0]/ (W*1.15)
    cw,ch=int(W*1.15/(z*1.0)), int(H*1.15/(z*1.0))
    cw=int(bg.size[0]/z/1.15*1.0); ch=int(bg.size[1]/z/1.15)
    x=(bg.size[0]-cw)//2; y=(bg.size[1]-ch)//2
    return bg.crop((x,y,x+cw,y+ch)).resize((W,H),Image.BILINEAR)
ease=lambda x: 0 if x<=0 else 1 if x>=1 else (1-math.cos(math.pi*x))/2
def fade(t,a,d=0.5,out=None,od=0.4):
    v=ease((t-a)/d)
    if out is not None: v*=1-ease((t-out)/od)
    return v
def text(img,s,font,y,fill,alpha,dy=0,anchor='mm'):
    if alpha<=0: return
    lay=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.text((W//2,y+int((1-alpha)*dy)),s,font=font,fill=fill+(int(255*alpha),),anchor=anchor)
    img.alpha_composite(lay)
GT=0
def scene(name,dur,draw):
    tmp=f'/home/claude/video/{name}.tmp.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
    global GT
    n=int(round(dur*FPS))
    for i in range(n):
        t=i/FPS
        img=background(GT+t,16).convert('RGBA')
        draw(img,t)
        p.stdin.write(img.convert('RGB').tobytes())
    p.stdin.close(); assert p.wait()==0
    os.replace(tmp,f'/home/claude/video/{name}.mp4'); GT+=dur
def frame(draw,t,gt):
    img=background(gt,16).convert('RGBA'); draw(img,t); return img.convert('RGB')

def s1(img,t):
    text(img,'Às 8 da manhã,',serif(88,'Italic'),700,SOFT,fade(t,0.2,0.6,3.0),20)
    text(img,'o pão na chapa custa',serif(88,'Italic'),800,SOFT,fade(t,0.5,0.6,3.0),20)
    text(img,'R$ 8',serif(300,'SemiBold'),1040,WHITE,fade(t,1.2,0.5,3.0),30)
def s2(img,t):
    text(img,'Às 4 da tarde,',serif(88,'Italic'),700,SOFT,fade(t,0.1,0.5,3.0),20)
    a=fade(t,0.4,0.4,3.0)
    # o 8 sobe e sai, o 9 entra de baixo
    k=ease((t-1.0)/0.5)
    if a>0:
        lay=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
        f=serif(300,'SemiBold'); tw=d.textlength('R$ 8',font=f); x0=W//2-tw/2
        d.text((x0,1040),'R$',font=f,fill=WHITE+(int(255*a),),anchor='lm')
        cx=x0+d.textlength('R$ ',font=f)
        if k<1: d.text((cx,1040-int(k*160)),'8',font=f,fill=WHITE+(int(255*a*(1-k)),),anchor='lm')
        if k>0: d.text((cx,1040+int((1-k)*160)),'9',font=f,fill=ACC+(int(255*a*k),),anchor='lm')
        img.alpha_composite(lay)
def s3(img,t):
    text(img,'O pão é o mesmo.',serif(110,'SemiBold'),860,WHITE,fade(t,0.2,0.6,4.0),20)
    text(img,'O que mudou',serif(110,'Italic'),1040,ACC,fade(t,1.8,0.6,4.0),20)
    text(img,'foi o dinheiro.',serif(110,'Italic'),1155,ACC,fade(t,2.2,0.6,4.0),20)
cv=cover.resize((560,750),Image.LANCZOS)
def s4(img,t):
    a=fade(t,0.1,0.7)
    if a>0:
        c=cv.convert('RGBA'); c.putalpha(int(255*a))
        sh=Image.new('RGBA',(c.width+60,c.height+60),(0,0,0,0)); ImageDraw.Draw(sh).rectangle((30,30,c.width+30,c.height+30),fill=(0,0,0,int(150*a))); sh=sh.filter(ImageFilter.GaussianBlur(18))
        y=230+int((1-a)*40); img.alpha_composite(sh,((W-sh.width)//2,y-10)); img.alpha_composite(c,((W-c.width)//2,y))
    text(img,'Um romance sobre o preço das coisas',serif(64,'Italic'),1110,WHITE,fade(t,0.9,0.6),16)
    text(img,'e o valor das pessoas.',serif(64,'Italic'),1180,WHITE,fade(t,1.1,0.6),16)
    text(img,'LIVRO COMPLETO GRÁTIS',sans(40,'SemiBold'),1320,ACC,fade(t,1.8,0.5),12)
    text(img,'antemanha.pages.dev/tiktok',sans(50,'Bold'),1395,WHITE,fade(t,2.0,0.5),12)

if sys.argv[1:]==['preview']:
    for nm,fn,t,gt in [('p1',s1,2.5,2.5),('p2',s2,2.2,6),('p3',s3,3.2,10),('p4',s4,3.5,14)]:
        frame(fn,t,gt).save(f'/home/claude/video/{nm}.jpg',quality=88)
else:
    scene('s1',3.5,s1); scene('s2',3.5,s2); scene('s3',4.5,s3); scene('s4',5.0,s4)
    open('/home/claude/video/list.txt','w').write(''.join(f"file 's{i}.mp4'\n" for i in range(1,5)))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','/home/claude/video/list.txt','-c','copy','/home/claude/video/out.mp4'],check=True)
