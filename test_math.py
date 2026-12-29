"""python test_math.py [BUILD.xml] : every check of the combo math, side by side. About a minute. Run it after any change to rules.lua, core.lua or packs.lua, and after a new Path of Building."""
import os,re,sys
from concurrent.futures import ThreadPoolExecutor
from optimize import H,lua,pick
IN=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else H+'/test_build.xml'
def rules(combo): lua('test_combo.lua',IN=H+'/test_build.xml',COMBO=combo); return 'rules hold for '+combo
def agree(seed): # the formula against the same fight played with dice
    w=float(re.search(r'WORST ([\d.]+)%',lua('check_combos.lua',IN=IN,SEED=seed,N=12))[1]); assert w<12,'formula and replay differ by %.1f%% (seed %d)'%(w,seed); return '12 random combos, formula and replay within %.1f%%'%w
def audit(_):
    t=lua('audit.lua',IN=IN,COMBO='Fire Trap, Dagger Stab x4',CLEAR='Fire Trap'); n,m=re.search(r'AUDIT\|(\d+)\|(\d+)',t).groups(); return '%s lines taken off, %s not in the math'%(n,m)
def finder(_): b,p=pick(H+'/test_build.xml',None,None); assert b and p; return 'best combos: %s / %s'%(b,p)
C=['Fire Trap, Concussive Trap x2, Dagger Stab x4','Freezing Mark, Freezing Trap x2, Concussive Trap x2, Dagger Stab x4','Fire Trap, Dodge 1.5, Dagger Stab x4, dodge 1 sec','Dagger Stab x4, Dodge 2s','Fire Trap, Dagger Stab x20, Dodge 3s','Shroud, Fire Trap, Dagger Stab x4','Dagger Stab x4, Shroud','Shroud, Fire Trap x2, Dagger Stab x4','Pestilent Volley, Fire Trap, Dagger Stab x4',"Viper Strike, Viper's Bite, Dagger Stab"]
if __name__=='__main__':
    bad=0
    with ThreadPoolExecutor(max(2,min(8,(os.cpu_count() or 4)//2))) as ex:
        for f,j in [(f,ex.submit(f,x)) for f,x in [(finder,0),(audit,0)]+[(agree,i) for i in(1,2,3,4)]+[(rules,c) for c in C]]:
            try: print('ok  ',j.result())
            except (Exception,SystemExit) as e: bad+=1; print('FAIL',f.__name__,str(e)[-300:])
    raise SystemExit(bad and '%d checks failed'%bad)
