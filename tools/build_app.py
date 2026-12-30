"""python tools/build_app.py [FOLDER] : makes the installer, FOLDER/PoE2-Respec-Setup.exe, and the app it puts on the computer, FOLDER/PoE2 Respec. Give another folder than dist while the app in dist is open.
Needs only this Python, ./pob and the C# compiler that ships with Windows. The pictures of the tree belong to Grinding Gear Games: --no-pictures leaves them out, for a release."""
import glob,importlib.util,marshal,modulefinder,os,re,shutil,struct,subprocess,sys,zipfile
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(H); more=sys.argv[1:]; art='--no-pictures' not in more; O=([x for x in more if x[0]!='-'] or ['dist'])[0]; D=O+'/PoE2 Respec'; A=D+'/app'; B=sys.base_prefix; shutil.rmtree(D,ignore_errors=True)
VERSION=re.search(r"VERSION='([\d.]+)'",open('respec/look.py',encoding='utf8').read())[1]
def cp(src,dst,*skip):
    if os.path.isdir(src): shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__',*skip))
    else: os.makedirs(os.path.dirname(dst),exist_ok=True); shutil.copy2(src,dst)
cp('respec',A+'/respec'); cp('LICENSE',A+'/LICENSE')
for f in glob.glob('pob/src/*.lua')+glob.glob('pob/src/TreeData/*/tree*.lua')+['pob/src/TreeData/1_0/tree.json','pob/LICENSE.md','pob/runtime/lua51.dll','pob/runtime/lua-utf8.dll']: cp(f,A+'/'+f.replace('\\','/'))
for x in('png','json'): art and os.path.isfile('out/icons.'+x) and cp('out/icons.'+x,A+'/out/icons.'+x) # the pictures for the map, from tools/icons.mjs. The app works without them
for f in('src/Modules','src/Classes','src/Data','runtime/lua'): cp('pob/'+f,A+'/pob/'+f,'*.zst')
# Python: only the parts that the app's own files ask for, the way Python's own small download is made
f=modulefinder.ModuleFinder(path=['respec',B+'/Lib',B+'/DLLs'],excludes=['pydoc','doctest','pdb','unittest','test','xmlrpc','multiprocessing']); own=glob.glob('respec/*.py')
for p in own: f.run_script(p)
for n in('encodings.idna','_strptime'): f.import_hook(n) # Python itself loads these when it goes online or reads a date, so no file asks for them
parts={n:m.__file__ for n,m in f.modules.items() if m.__file__ and os.path.normcase(os.path.abspath(m.__file__)).startswith(os.path.normcase(B))}
for p in glob.glob(B+'/Lib/encodings/[!_]*.py'): parts.setdefault('encodings.'+os.path.basename(p)[:-3],p)
os.makedirs(A+'/py/DLLs')
with zipfile.ZipFile(A+'/py/python%d%d.zip'%sys.version_info[:2],'w') as z: # not packed twice: the installer packs it
    for n,p in sorted(parts.items()):
        if p.endswith('.py'):
            n=n.replace('.__init__',''); at=n.replace('.','/')+('/__init__' if os.path.basename(p)=='__init__.py' else ''); src=open(p,'rb').read(); z.writestr(at+'.pyc',importlib.util.MAGIC_NUMBER+bytes(12)+marshal.dumps(compile(src,os.path.basename(p),'exec',optimize=2,dont_inherit=True)))
        else: cp(p,A+'/py/DLLs/'+os.path.basename(p))
open(A+'/py/python%d%d._pth'%sys.version_info[:2],'w').write('python%d%d.zip\nDLLs\n'%sys.version_info[:2])
for p in['python.exe','pythonw.exe','LICENSE.txt']+[os.path.basename(x) for x in glob.glob(B+'/*.dll')]: cp(B+'/'+p,A+'/py/'+p)
for p in glob.glob(B+'/DLLs/*.dll'): os.path.basename(p)!='sqlite3.dll' and cp(p,A+'/py/DLLs/'+os.path.basename(p))
cp(B+'/tcl',A+'/py/tcl','demos','tzdata','msgs','images','*.lib','*.sh','dde*','reg*','tix*','nmake','tdbc*','itcl*','sqlite*','thread*')
# the two programs, and the icon they share
sys.path.insert(0,'respec'); from paint import Paint
def icon(n): p=Paint(n,n); p.disc(n/2,n/2,n*.42,'#ecc56c'); p.disc(n/2,n/2,n*.2,'#14161c'); return struct.pack('<IiiHHIIiiII',40,n,2*n,1,32,0,4*n*n,0,0,0,0)+p.flat()+bytes((n+31)//32*4*n)
pics=[(n,icon(n)) for n in(16,24,32,48,64)]; at=6+16*len(pics); head=struct.pack('<HHH',0,1,len(pics))
for n,b in pics: head+=struct.pack('<BBBBHHII',n,n,0,0,1,32,len(b),at); at+=len(b)
open(O+'/app.ico','wb').write(head+b''.join(b for _,b in pics))
open(O+'/version.cs','w').write('[assembly:System.Reflection.AssemblyTitle("PoE2 Respec")][assembly:System.Reflection.AssemblyProduct("PoE2 Respec")][assembly:System.Reflection.AssemblyVersion("%s.0")][assembly:System.Reflection.AssemblyInformationalVersion("%s")]'%(VERSION,VERSION))
def program(out,*more): subprocess.run([os.environ['WINDIR']+'/Microsoft.NET/Framework64/v4.0.30319/csc.exe','/nologo','/optimize','/target:winexe','/r:System.IO.Compression.dll','/r:System.IO.Compression.FileSystem.dll','/r:Microsoft.CSharp.dll','/win32icon:'+os.path.abspath(O+'/app.ico'),'/out:'+out,*more,'tools\\app.cs',os.path.abspath(O+'/version.cs')],check=True)
program(D+'/PoE2 Respec.exe')
with zipfile.ZipFile(O+'/app.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for d,_,files in os.walk(D):
        for x in files: z.write(d+'/'+x,os.path.relpath(d+'/'+x,D))
program(O+'/PoE2-Respec-Setup.exe','/resource:'+os.path.abspath(O+'/app.zip')+',app.zip')
for x in('app.zip','app.ico','version.cs'): os.remove(O+'/'+x)
size=lambda p:sum(os.path.getsize(d+'/'+x) for d,_,fs in os.walk(p) for x in fs) if os.path.isdir(p) else os.path.getsize(p)
print('%s/PoE2-Respec-Setup.exe %.1f MB, %.0f MB once installed, version %s'%(O,size(O+'/PoE2-Respec-Setup.exe')/1e6,size(D)/1e6,VERSION))
