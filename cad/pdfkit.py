"""Layout helpers for the assembly guide (reportlab canvas, Rubik). Coordinates: y counts DOWN from the top of the page."""
import sys,os,io,json,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from reportlab.pdfgen import canvas; from reportlab.lib.pagesizes import A4; from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics; from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph; from reportlab.lib.styles import ParagraphStyle; from reportlab.lib.colors import HexColor as HX,Color
from PIL import Image,ImageChops
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W,H=A4; ML=40.; CW=W-2*ML; TOP=40.; BOT=H-46.
for n,f in(('R','Regular'),('M','Medium'),('B','Bold')): pdfmetrics.registerFont(TTFont('Rubik-'+n,ROOT+'/docs/fonts/Rubik-%s.ttf'%f))
pdfmetrics.registerFontFamily('Rubik-R',normal='Rubik-R',bold='Rubik-B',italic='Rubik-M',boldItalic='Rubik-B')
YEL,BLU,RED,INK,CRE='#FFC91F','#2456E6','#E63B16','#2B2A27','#EFE6CF'; GRY='#6d6b64'; LINE='#d9d5c8'; PB,PY,PR,PG='#EAF0FF','#FFF5D1','#FDEAE4','#F5F3EC'
FILC=dict(cream=CRE,yellow=YEL,blue=BLU,red=RED,black=INK,any='#c9c6bc')
def st(size=10,lead=None,font='Rubik-R',color=INK,align=0): return ParagraphStyle('s%s%s%s%s'%(size,lead,font,color),fontName=font,fontSize=size,leading=lead or size*1.42,textColor=HX(color),alignment=align)
class Doc:
    def __init__(s,path,title):
        s.c=canvas.Canvas(path,pagesize=A4); s.c.setTitle(title); s.c.setSubject('Assembly guide'); s.c.setAuthor(''); s.n=0; s.toc=[]; s.path=path; s.refs={}; s.known={}
    # --- primitives
    def text(s,t,x,y,w,style=None,**k):
        """paragraph with its top at y; returns its height"""
        q=Paragraph(t,style or st(**k)); _,h=q.wrap(w,2000); q.drawOn(s.c,x,H-y-h); return h
    def height(s,t,w,style=None,**k): return Paragraph(t,style or st(**k)).wrap(w,2000)[1]
    def box(s,x,y,w,h,fill=None,r=8,stroke=None,lw=1.):
        s.c.saveState(); 
        if fill: s.c.setFillColor(HX(fill))
        if stroke: s.c.setStrokeColor(HX(stroke)); s.c.setLineWidth(lw)
        s.c.roundRect(x,H-y-h,w,h,min(r,h/2,w/2),stroke=1 if stroke else 0,fill=1 if fill else 0); s.c.restoreState()
    def line(s,x0,y0,x1,y1,col=LINE,lw=.8,dash=None):
        s.c.saveState(); s.c.setStrokeColor(HX(col)); s.c.setLineWidth(lw); s.c.setLineCap(1)
        if dash: s.c.setDash(*dash)
        s.c.line(x0,H-y0,x1,H-y1); s.c.restoreState()
    def label(s,t,x,y,size=9,font='Rubik-R',col=INK,anchor='l'):
        """single line, y = baseline"""
        s.c.saveState(); s.c.setFont(font,size); s.c.setFillColor(HX(col)); {'l':s.c.drawString,'c':s.c.drawCentredString,'r':s.c.drawRightString}[anchor](x,H-y,t); s.c.restoreState()
    def dot(s,x,y,r,fill,stroke=None,lw=1.):
        s.c.saveState(); s.c.setFillColor(HX(fill)); 
        if stroke: s.c.setStrokeColor(HX(stroke)); s.c.setLineWidth(lw)
        s.c.circle(x,H-y,r,stroke=1 if stroke else 0,fill=1); s.c.restoreState()
    def badge(s,t,x,y,r=8.5,fill=BLU,col='#ffffff',size=None):
        s.dot(x,y,r,fill); z=size or r*1.2; s.label(t,x,y+z*.36,z,'Rubik-B',col,'c')
    def tick(s,x,y,k=1.,col='#ffffff',lw=2.2):
        s.c.saveState(); s.c.setStrokeColor(HX(col)); s.c.setLineWidth(lw); s.c.setLineCap(1); s.c.setLineJoin(1); p=s.c.beginPath(); p.moveTo(x-4.*k,H-y); p.lineTo(x-1.*k,H-(y+3.2*k)); p.lineTo(x+4.4*k,H-(y-3.8*k)); s.c.drawPath(p); s.c.restoreState()
    # --- pages
    def page(s,title=None,kicker=None,num=None,sub=None,color=YEL,mark=None):
        if s.n: s.c.showPage()
        s.n+=1; y=TOP
        if s.n>1:
            s.label('Turing machine · assembly guide',ML,H-24,7.6,'Rubik-R',GRY); s.box(W-ML-26,H-33,26,14,PG,7); s.label(str(s.n),W-ML-13,H-23,8,'Rubik-M',INK,'c')
        if mark: s.refs[mark]=s.n; s.c.bookmarkPage(mark); s.c.addOutlineEntry((('%s. '%num if num else '')+(title or mark)),mark,1 if num else 0)
        if title:
            x=ML
            if num: s.box(ML,y,44,44,color,11); s.label(str(num),ML+22,y+30.5,24 if len(str(num))<3 else 18,'Rubik-B','#ffffff' if color in(BLU,RED,INK) else INK,'c'); x=ML+56
            if kicker and not num: s.label(kicker.upper(),x,y+8,8,'Rubik-M',GRY); y+=6
            h=s.text(title,x,y-2+(0 if sub or not num else 9),CW-(x-ML),st(23,27,'Rubik-B')); y2=y+h-2
            if sub: y2+=s.text(sub,x,y+h,CW-(x-ML),st(10.2,14,'Rubik-R',GRY))
            return max(y2,TOP+44 if num else 0)+12
        return y
    # --- pictures
    def picture(s,path,labels=(),pad=8,crop=True):
        """-> (reader, w/h, function that maps picture pixels to 0..1 inside the crop)"""
        k=(path,crop,pad)
        if k not in s.known:
            im=Image.open(path).convert('RGB'); b=(0,0)+im.size
            if crop:
                d=ImageChops.difference(im,Image.new('RGB',im.size,(255,255,255))).convert('L').point(lambda v:255 if v>6 else 0); b=d.getbbox() or b; L=[q[1] for q in labels]; M_=[q[2] for q in labels]
                b=(max(0,min([b[0]]+L)-pad),max(0,min([b[1]]+M_)-pad),min(im.size[0],max([b[2]]+L)+pad),min(im.size[1],max([b[3]]+M_)+pad)); b=tuple(int(v) for v in b); im=im.crop(b)
            s.known[k]=(im,b)
        return s.known[k]
    def image(s,path,x,y,w,h,labels=(),crop=True,pad=8,align='c',dpi=230,valign='c',mul=None):
        """fits the picture into the box; returns (x,y,w,h) of the drawn picture and the pixel mapping"""
        im,b=s.picture(path,labels,pad,crop); iw,ih=im.size; k=min(w/iw,h/ih); dw,dh=iw*k,ih*k; dx=x+{'l':0,'c':(w-dw)/2,'r':w-dw}[align]; dy=y+{'t':0,'c':(h-dh)/2,'b':h-dh}[valign]; px=int(dw/72*dpi)
        q=im if px>=iw else im.resize((px,max(1,int(px*ih/iw))),Image.LANCZOS); q=q if mul is None else ImageChops.multiply(q,Image.new('RGB',q.size,mul)); f=io.BytesIO(); q.save(f,'JPEG',quality=90,subsampling=0); f.seek(0); s.c.drawImage(ImageReader(f),dx,H-dy-dh,dw,dh)
        return (dx,dy,dw,dh),(lambda u,v: (dx+(u-b[0])*k,dy+(v-b[1])*k))
    # --- composed blocks
    def rod(s,d,l,x,y,w,scale=None):
        """steel rod, drawn lying, centred in the box x..x+w at height y"""
        L=min(w,max(9.,w*(l/216.)**.6)) if scale is None else l*scale; t=d*1.15; x0=x+(w-L)/2 if scale is None else x; c=s.c; c.saveState(); p=c.beginPath(); p.roundRect(x0,H-y-t/2,L,t,min(1.2,t/3)); c.clipPath(p,stroke=0); c.linearGradient(0,H-y+t/2,0,H-y-t/2,(HX('#e3e8ee'),HX('#b4bcc7'),HX('#7f8894')),(0,.45,1)); c.restoreState()
        c.saveState(); c.setStrokeColor(HX('#5f6772')); c.setLineWidth(.6); c.roundRect(x0,H-y-t/2,L,t,min(1.2,t/3),stroke=1,fill=0); c.restoreState(); return L
    def ball(s,x,y,r):
        c=s.c; c.saveState(); p=c.beginPath(); p.circle(x,H-y,r); c.clipPath(p,stroke=0); c.radialGradient(x-r*.35,H-y+r*.35,r*1.6,(HX('#f4f7fa'),HX('#aab2bd'),HX('#6f7782')),(0,.5,1)); c.restoreState(); s.c.saveState(); s.c.setStrokeColor(HX('#5f6772')); s.c.setLineWidth(.5); s.c.circle(x,H-y,r,stroke=1,fill=0); s.c.restoreState()
    def bullets(s,items,x,y,w,size=10,lead=14.2,gap=5,cols=2,cgap=22,draw=True,fill=BLU,first=1):
        """numbered lines in columns; returns the height"""
        cw=(w-cgap*(cols-1))/cols; hs=[s.height(t,cw-24,st(size,lead)) for t in items]; tot=sum(hs)+gap*len(hs); best=None
        if cols==1: split=[len(items)]
        else:
            for k in range(1,len(items)+1):
                a=sum(hs[:k])+gap*k; b=sum(hs[k:])+gap*(len(hs)-k); m=max(a,b)
                if a>=b-.1 and (best is None or m<best[0]): best=(m,k)
            split=[best[1],len(items)]
        if draw:
            i=0
            for c,e in enumerate(split):
                yy=y
                while i<e: xx=x+c*(cw+cgap); s.badge(str(i+first),xx+8,yy+8,8,fill,'#ffffff' if fill in(BLU,RED,INK) else INK); s.text(items[i],xx+24,yy,cw-24,st(size,lead)); yy+=hs[i]+gap; i+=1
        return max(sum(hs[a:b])+gap*(b-a) for a,b in zip([0]+split,split))
    def check(s,t,x,y,w,kind='check',draw=True,size=10,lead=14.2):
        """yellow box (check) or red box (care)"""
        head,bg,col=dict(check=('Check',PY,YEL),care=('Careful',PR,RED),note=('Good to know',PG,GRY))[kind]; tw=w-58; h=s.height(t,tw,st(size,lead))+s.height(head,tw,st(size,lead,'Rubik-B'))+16
        if draw:
            s.box(x,y,w,h,bg,9); s.dot(x+22,y+h/2,11,col)
            if kind=='check': s.tick(x+22,y+h/2,1.15,INK)
            else: s.label('!' if kind=='care' else 'i',x+22,y+h/2+5,14,'Rubik-B','#ffffff','c')
            hh=s.text(head,x+44,y+7,tw,st(size,lead,'Rubik-B')); s.text(t,x+44,y+7+hh,tw,st(size,lead))
        return h
    def table(s,rows,x,y,widths,size=8.6,lead=11.6,head=True,pad=5,zebra=True,bold0=False,hcol=INK,draw=True):
        """rows of strings (reportlab markup) or callables(doc,x,y,w,h)"""
        yy=y
        for i,r in enumerate(rows):
            hd=head and i==0; S_=[st(size,lead,'Rubik-M' if hd or (bold0 and j==0) else 'Rubik-R','#ffffff' if hd else INK) for j in range(len(r))]
            hh=max([s.height(q,widths[j]-2*pad,S_[j]) if isinstance(q,str) else (q.h if hasattr(q,'h') else 0) for j,q in enumerate(r)])+2*pad-1
            if draw:
                if hd: s.box(x,yy,sum(widths),hh,hcol,5)
                elif zebra and i%2==0: s.box(x,yy,sum(widths),hh,PG,3)
                xx=x
                for j,q in enumerate(r):
                    if isinstance(q,str): s.text(q,xx+pad,yy+pad-1,widths[j]-2*pad,S_[j])
                    else: q(s,xx,yy,widths[j],hh)
                    xx+=widths[j]
            yy+=hh
        return yy-y
    def swatch(s,col,x,y,r=5): s.dot(x,y,r,FILC[col],'#9b988d' if col=='cream' else None,.6)
    def pill(s,t,x,y,tx=None,ty=None,size=8.6,fill='#ffffff'):
        """small name tag centred at x,y with a line to tx,ty"""
        w=pdfmetrics.stringWidth(t,'Rubik-M',size)+12
        if tx is not None: s.line(x,y,tx,ty,INK,.8); s.dot(tx,ty,1.8,INK)
        s.box(x-w/2,y-7.5,w,15,fill,7.5,INK,.8); s.label(t,x,y+3.1,size,'Rubik-M',INK,'c')
    def callouts(s,labs,box,left=None,right=None,size=8.6,pad=5):
        """labs = [(text,x,y)] in page coordinates. names in a left and a right column with thin lines"""
        bx,by,bw,bh=box; mid=bx+bw/2; L=sorted([l for l in labs if l[1]<mid],key=lambda q:q[2]); R_=sorted([l for l in labs if l[1]>=mid],key=lambda q:q[2])
        for side,Q in(('l',L),('r',R_)):
            if not Q: continue
            n=len(Q); gap=17.; ys=[q[2] for q in Q]
            for _ in range(200):
                for i in range(n-1):
                    d=gap-(ys[i+1]-ys[i])
                    if d>0: ys[i]-=d/2; ys[i+1]+=d/2
            for (t,px,py),yy in zip(Q,ys):
                w=pdfmetrics.stringWidth(t,'Rubik-M',size)+12; x0=(left if left is not None else bx) if side=='l' else (right if right is not None else bx+bw)-w
                xe=x0+w if side=='l' else x0; s.line(xe,yy,px,py,INK,.7); s.dot(px,py,1.8,INK); s.box(x0,yy-7.5,w,15,'#ffffff',7.5,INK,.7); s.label(t,x0+6,yy+3,size,'Rubik-M')
