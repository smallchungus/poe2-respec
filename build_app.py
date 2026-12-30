"""python build_app.py [FOLDER] : makes dist/PoE2 Respec (double-click app) and a zip of it. Give another folder than dist while the app in dist is open. Needs only this Python, ./pob and the C# compiler that ships with Windows."""
import glob,os,shutil,subprocess,sys
H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H); O=(sys.argv[1:] or ['dist'])[0]; D=O+'/PoE2 Respec'; A=D+'/app'; B=sys.base_prefix; shutil.rmtree(D,ignore_errors=True)
def cp(src,dst,*skip):
    if os.path.isdir(src): shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__',*skip))
    else: os.makedirs(os.path.dirname(dst),exist_ok=True); shutil.copy2(src,dst)
for f in('optimize.py','app.py','overlay.py','paint.py','connect.py','quests.py','item.lua','pob.py','core.lua','rules.lua','packs.lua','moods.lua','skips.lua','audit.lua','opt.lua','combos.lua','rescore.lua','steps.lua','dress.lua','grow.lua','gems.lua','buffs.lua','items.lua','LICENSE'): cp(f,A+'/'+f)
for f in glob.glob('pob/src/*.lua')+glob.glob('pob/src/TreeData/*/tree*.lua')+['pob/src/TreeData/1_0/tree.json','pob/LICENSE.md','pob/runtime/lua51.dll','pob/runtime/lua-utf8.dll']: cp(f,A+'/'+f.replace('\\','/'))
for x in('png','json'): os.path.isfile('out/icons.'+x) and cp('out/icons.'+x,A+'/icons.'+x) # the pictures for the map, from icons.mjs. The app works without them
for f in('src/Modules','src/Classes','src/Data','runtime/lua'): cp('pob/'+f,A+'/pob/'+f)
for f in['python.exe','pythonw.exe','LICENSE.txt']+[os.path.basename(x) for x in glob.glob(B+'/*.dll')]: cp(B+'/'+f,A+'/py/'+f)
cp(B+'/DLLs',A+'/py/DLLs','_test*','*.ico','*.cat','sqlite3.dll','_sqlite3.pyd')
cp(B+'/Lib',A+'/py/Lib','site-packages','test','tests','idlelib','lib2to3','ensurepip','distutils','turtledemo','unittest','pydoc_data','venv','sqlite3')
cp(B+'/tcl',A+'/py/tcl','demos','tzdata','*.lib','*.sh','dde*','reg*','tix*','nmake')
subprocess.run([os.environ['WINDIR']+'/Microsoft.NET/Framework64/v4.0.30319/csc.exe','/nologo','/target:winexe','/out:'+D+'/PoE2 Respec.exe','launcher.cs'],check=True)
print(shutil.make_archive(O+'/PoE2-Respec-Windows','zip',O,'PoE2 Respec'),os.path.getsize(O+'/PoE2-Respec-Windows.zip')//10**6,'MB')
