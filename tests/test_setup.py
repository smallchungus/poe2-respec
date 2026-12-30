"""python tests/test_setup.py FOLDER : tries the installer that build_app.py put in FOLDER, on copies in a new scratch folder. It never touches an installed app."""
import os,subprocess,sys,tempfile,time
F=os.path.abspath(sys.argv[1]); EXE=F+'/PoE2-Respec-Setup.exe'; T=tempfile.mkdtemp(prefix='respec setup '); D=T+'\\a folder (1)\\PoE2 Respec'
def setup(exe=EXE,to=D): t=time.time(); r=subprocess.run([exe,'/to',to,'/quiet'],capture_output=True,timeout=100); return r.returncode,time.time()-t
def files(d): return {os.path.relpath(p+'/'+x,d):os.path.getsize(p+'/'+x) for p,_,fs in os.walk(d) for x in fs}
want=files(F+'/PoE2 Respec'); py=D+'\\app\\py\\python.exe'
def whole(): assert files(D)==want and sorted(os.listdir(os.path.dirname(D)))==['PoE2 Respec'],'not the same files'
def runs():
    o=subprocess.run([py,'-I','-c','import sys;sys.path.insert(0,sys.argv[1]);import app,optimize,socket,ssl,time;ssl.create_default_context();socket.getaddrinfo("localhost",443);time.strptime("2026","%Y");print("fine")',D+'\\app\\respec'],capture_output=True,text=True); assert 'fine' in o.stdout,o.stderr
c,t=setup(); assert c==0; whole(); runs(); print('ok   a new install, %.0f s'%t)
os.remove(D+'\\app\\respec\\optimize.py'); open(D+'\\app\\respec\\old.py','w').close(); c,t=setup(); assert c==0; whole(); print('ok   again over a damaged one, everything is back and nothing old stays')
p=subprocess.Popen([py,'-c','import time;time.sleep(60)'],cwd=D); time.sleep(.5); c,t=setup(); assert c==0 and p.poll() is not None; whole(); print('ok   while the app is open')
b=open(EXE,'rb').read(); half=T+'\\half.exe'; open(half,'wb').write(b[:len(b)//2])
try: c,_=setup(half)
except OSError: c=1
assert c; whole(); print('ok   half a download changes nothing')
hold=open(D+'\\app\\LICENSE'); c,_=setup(); hold.close(); assert c and files(D)==want; runs(); c,_=setup(); assert c==0; whole(); print('ok   a file in use changes nothing, and the next try works')
subprocess.run([D+'\\PoE2 Respec.exe','/remove',T],timeout=30); assert os.path.isfile(half) and os.path.isdir(D); u=T+'\\remove.exe'; open(u,'wb').write(open(D+'\\PoE2 Respec.exe','rb').read()); subprocess.run([u,'/remove',D],timeout=60); assert not os.path.exists(D) and os.path.isfile(half); print('ok   taken off again, and only this app')
for x in(half,u): os.remove(x)
os.rmdir(os.path.dirname(D)); os.rmdir(T); print('ok')
