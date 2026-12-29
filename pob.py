import ctypes,sys,os
repo,script=map(os.path.abspath,sys.argv[1:3])
if sys.argv[2]=='-': script=os.path.abspath(__file__) # the script comes later, from this same folder
rt=repo+'/runtime'; os.add_dll_directory(rt); os.environ['PATH']=rt+';'+os.environ['PATH']
os.environ['LUA_PATH']=(rt+'/lua/?.lua;'+rt+'/lua/?/init.lua;./?.lua').replace('\\','/'); os.environ['LUA_CPATH']=(rt+'/?.dll').replace('\\','/')
L=ctypes.CDLL(rt+'/lua51.dll'); L.luaL_newstate.restype=ctypes.c_void_p; L.lua_tolstring.restype=ctypes.c_char_p
v=ctypes.c_void_p; st=v(L.luaL_newstate()); L.luaL_openlibs(st); os.chdir(repo+'/src')
def run(p):
  if L.luaL_loadfile(st,p.encode()) or L.lua_pcall(st,0,0,0):
    print('LUA ERROR',L.lua_tolstring(st,-1,None).decode('utf8','replace')); sys.exit(1)
L.luaL_loadstring(st,('arg={};LIB=[['+os.path.dirname(script).replace('\\','/')+'/lib.lua]]').encode()); L.lua_pcall(st,0,0,0)
run('HeadlessWrapper.lua')
if sys.argv[2]=='-': # started early: wait for one line that says which script to run, and with what settings
  import json; line=sys.stdin.buffer.readline() or sys.exit(); script,env=json.loads(line); q=lambda s:'"'+''.join('\\%03d'%b for b in s.encode())+'"'
  L.luaL_loadstring(st,('local E={'+','.join('[%s]=%s'%(q(k),q(v)) for k,v in env.items())+'} os.getenv=function(k) return E[k] end').encode()); L.lua_pcall(st,0,0,0)
run(script)
