"""Pictures and links of the page. Needs out/pics (cad/platepics.py), out/plates.json and the two films (ffmpeg).
Writes web/plates/NN.webp, web/film/*.webp, and the list of plates in web/index.html with a link to every print project."""
import os,re,json,glob,subprocess,io
from PIL import Image,ImageChops
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; W=R+'web/'
NM={'Side plate power':'Side plate, crank side','Side plate far':'Side plate, far side'}
STILL={'how-it-works':5.,'assembly':105.}          # seconds into the film
def plates():
    d=json.load(open(R+'out/plates.json')); H=[]; os.makedirs(W+'plates',exist_ok=True)
    for i in sorted(map(int,d)):
        im=Image.open(R+'out/pics/plate_%02d.png'%i).convert('RGBA'); bg=Image.new('RGBA',im.size,'white'); bg.alpha_composite(im); im=bg.convert('RGB')
        im=im.crop(ImageChops.difference(im,Image.new('RGB',im.size,'white')).getbbox()); im.thumbnail((640,540),Image.LANCZOS); im.save(W+'plates/%02d.webp'%i,quality=80,method=6)
        p=d[str(i)]; t=p['time']/60; n=NM.get(p['name'],p['name']); f,=glob.glob(R+'out/plates/%02d_*.3mf'%i)
        H.append(f'<a href="../out/plates/{os.path.basename(f)}" download><figure><img src="plates/{i:02d}.webp" width="{im.width}" height="{im.height}" loading="lazy" alt="Download plate"><figcaption><b>{i}. {n}{" (optional)" if i>15 else ""}</b>{p["colour"].capitalize()} PLA, {int(t//60)} h {int(t%60):02d}, {p["weight"]:.0f} g</figcaption></figure></a>')
    h=open(W+'index.html',encoding='utf8').read(); h,k=re.subn(r'(<div class="plates">).*?(</div></section>)',lambda m:m[1]+''.join(H)+m[2],h,flags=re.S); assert k==1; open(W+'index.html','w',encoding='utf8').write(h); return len(H)
def films():
    os.makedirs(W+'film',exist_ok=True)
    for n,t in STILL.items():
        b=subprocess.run(['ffmpeg','-loglevel','error','-ss',str(t),'-i',R+'film/%s.mp4'%n,'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True,check=True).stdout
        im=Image.open(io.BytesIO(b)).convert('RGB'); c=im.getpixel((5,5)); im.paste(c,(0,1066,1920,1080))          # without the progress line
        if n=='assembly': im.paste(c,(60,900,700,1050))          # and without the caption
        im.resize((960,540),Image.LANCZOS).save(W+'film/%s.webp'%n,quality=82,method=6)
        if n=='how-it-works': im.resize((1280,720),Image.LANCZOS).save(R+'docs/machine.jpg',quality=88,optimize=True,progressive=True)          # README and link previews
if __name__=='__main__': print(plates(),'plates'); films()
