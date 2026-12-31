-- One calculator answers many questions, since loading Path of Building takes longer than most answers do. pob.py calls AGAIN for each of them.
-- An answer must not depend on the questions before it. So every script gets its own globals, and what core.lua changed inside Path of Building goes back first.
jit.opt.start("hotexit=60","maxtrace=8000","maxmcode=65536") -- with its own settings LuaJIT compiles 60,000 small pieces in 6 seconds, throws them away and starts over, which is a third of all the work
local parse,clock,FILES=modLib.parseMod,os.clock,{} -- FILES: each script is read once, so that what LuaJIT compiled for one question still works for the next
function AGAIN(script,E)
  os.getenv=function(k) return E[k] end modLib.parseMod=parse os.clock=clock math.randomseed(0) wipeGlobalCache() __mainObject__.promptMsg=nil build.abortSave=true -- it would save the last build when the next one opens, and fail
  for l,n in pairs(modLib.added or {}) do for i=#l,n+1,-1 do l[i]=nil end end modLib.added={}
  local own=setmetatable({},{__index=_G}) own._G=own own.dofile=function(p) FILES[p]=FILES[p] or assert(loadfile(p)) return setfenv(FILES[p],own)() end
  own.dofile(script) io.stdout:write("\nEND\n") io.stdout:flush() own=nil collectgarbage() end
print("READY") -- what comes before this is not an answer
