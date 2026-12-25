"""Bambu Studio command line helper: resolves the inherited system presets and slices a plate for the P1S."""
import json,os,subprocess,zipfile,re,sys
APP='/Applications/BambuStudio.app/Contents/MacOS/BambuStudio'; PR='/Applications/BambuStudio.app/Contents/Resources/profiles/BBL/'
def resolve(kind,name):
    d=json.load(open(PR+kind+'/'+name+'.json')); par=d.get('inherits','')
    base=resolve(kind,par) if par else {}
    base.update(d); return base
def presets(out,process=None,filament=None):
    os.makedirs(out,exist_ok=True); m=resolve('machine','Bambu Lab P1S 0.4 nozzle'); p=resolve('process','0.20mm Standard @BBL X1C'); f=resolve('filament','Bambu PLA Basic @BBL P1S 0.4 nozzle')
    p.update(process or {}); f.update(filament or {})
    for d,n in((m,'machine'),(p,'process'),(f,'filament')): d.pop('inherits',None); json.dump(d,open(out+'/%s.json'%n,'w'),indent=1)
    return [out+'/%s.json'%n for n in('machine','process','filament')]
def slice_plate(files,out3mf,cfg,extra=()):
    m,p,f=cfg; a=[APP,'--load-settings',m+';'+p,'--load-filaments',f,'--curr-bed-type','Textured PEI Plate','--arrange','0','--orient','0','--ensure-on-bed','--allow-newer-file','--slice','0','--debug','2','--export-3mf',os.path.basename(out3mf),'--outputdir',os.path.dirname(out3mf)]+list(extra)+list(files)
    r=subprocess.run(a,capture_output=True,text=True,timeout=900); return r
def info(f3mf):
    z=zipfile.ZipFile(f3mf); s=z.read('Metadata/slice_info.config').decode() if 'Metadata/slice_info.config' in z.namelist() else ''
    g=lambda k: re.findall(r'key="%s" value="([^"]*)"'%k,s); return dict(time=g('prediction'),weight=g('weight'),names=z.namelist(),warn=re.findall(r'<warning[^>]*>',s),fil=re.findall(r'<filament [^>]*>',s))
if __name__=='__main__':
    o=sys.argv[1]; c=presets(o); r=slice_plate(sys.argv[2:],o+'/test.3mf',c); print(r.returncode,r.stdout[-600:],r.stderr[-1500:])
    if os.path.exists(o+'/test.3mf'): i=info(o+'/test.3mf'); print(i)
