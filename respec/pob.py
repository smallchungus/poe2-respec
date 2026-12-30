import ctypes,sys,os
# Path of Building reads every line of the game again when it sees CI, which GitHub sets, and that takes much longer
repo,script=map(os.path.abspath,sys.argv[1:3])
rt=repo+'/runtime'; os.environ.pop('CI',None); os.add_dll_directory(rt); os.environ['PATH']=rt+';'+os.environ['PATH']
os.environ['LUA_PATH']=(rt+'/lua/?.lua;'+rt+'/lua/?/init.lua;./?.lua').replace('\\','/'); os.environ['LUA_CPATH']=(rt+'/?.dll').replace('\\','/')
L=ctypes.CDLL(rt+'/lua51.dll'); L.luaL_newstate.restype=ctypes.c_void_p; L.lua_tolstring.restype=ctypes.c_char_p
v=ctypes.c_void_p; st=v(L.luaL_newstate()); L.luaL_openlibs(st); os.chdir(repo+'/src')
def run(p,load=L.luaL_loadfile):
  if load(st,p.encode()) or L.lua_pcall(st,0,0,0):
    print('LUA ERROR',L.lua_tolstring(st,-1,None).decode('utf8','replace')); sys.exit(1)
L.luaL_loadstring(st,('arg={};LIB=[['+os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/lua/lib.lua]]').encode()); L.lua_pcall(st,0,0,0)
run('HeadlessWrapper.lua')
if sys.argv[2]!='-': run(script); sys.exit()
# This one stays open. Every line is a question: which script to run, and with what settings. END says that the answer is complete.
import json; run(os.path.dirname(os.path.abspath(__file__))+'/lua/again.lua'); q=lambda s:'"'+''.join('\\%03d'%b for b in s.encode())+'"'
L.luaL_loadstring(st,b'collectgarbage()'); L.lua_pcall(st,0,0,0)
for line in iter(sys.stdin.buffer.readline,b''): script,env=json.loads(line); run('AGAIN(%s,{%s})'%(q(script),','.join('[%s]=%s'%(q(k),q(v)) for k,v in env.items())),L.luaL_loadstring)
