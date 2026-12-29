"""python test_math.py [BUILD.xml] : every check of the combo math, side by side. About a minute. Run it after any change to rules.lua, core.lua or packs.lua, and after a new Path of Building."""
import os,re,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
from optimize import H,ascend,buffs,grow,lua,names,pick,priority,shopping,supports
IN=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else H+'/test_build.xml'
def rules(combo): lua('test_combo.lua',IN=H+'/test_build.xml',COMBO=combo); return 'rules hold for '+combo
def agree(seed): # the formula against the same fight played with dice, once more with Jagged Edge on
    w=float(re.search(r'WORST ([\d.]+)%',lua('check_combos.lua',IN=IN,SEED=seed,N=12,NEW='Jagged Edge' if seed==5 else None))[1]); assert w<12,'formula and replay differ by %.1f%% (seed %d)'%(w,seed); return '12 random combos, formula and replay within %.1f%%'%w
def audit(_):
    t=lua('audit.lua',IN=IN,COMBO='Fire Trap, Dagger Stab x4',CLEAR='Fire Trap'); n,m=re.search(r'AUDIT\|(\d+)\|(\d+)',t).groups(); return '%s lines taken off, %s not in the math'%(n,m)
def finder(_): b,p=pick(H+'/test_build.xml',None,None); assert b and p; return 'best combos: %s / %s'%(b,p)
def fit(more,out): # the made-up build with something extra on its weapon
    x=open(H+'/test_build.xml',encoding='utf8').read(); y=x.replace('80% increased Physical Damage</Item>','80% increased Physical Damage\n'+more+'</Item>',1); assert x!=y; open(out,'w',encoding='utf8').write(y); return out
def gems(_): # nothing you cannot get yet, and supports that really help
    t=tempfile.mkdtemp(); assert set(grow(H+'/test_build.xml',t+'/weak.xml',NEW='any')['new'])<set(grow(fit('+200 to all Attributes',t+'/in.xml'),t+'/fit.xml',NEW='any')['new']),'a gem you lack the attributes for is not one you can get'
    IN=t+'/in.xml'; a,b=(grow(IN,t+'/%s.xml'%g,NEW='any',GEM=g) for g in(None,5)); assert a['new'] and all(v<=a['level'] for _,v in a['new'].values()) and all(n<=5 for n,_ in b['new'].values()) and set(b['new'])<set(a['new']),(a['new'],b['new'])
    s,*_=supports(IN,.5,1,GEMS='Pestilent Volley',NEW='Pestilent Volley'); assert max(s['Pestilent Volley'][2:])>.05 and len(s['Pestilent Volley'][0].split(','))==2,s; return '%d new skills at level %d, %d with a level 5 gem'%(len(a['new']),a['level'],len(b['new']))
def extras(_): # a buff that fits, ascendancy points in order, and runes, each with what it adds
    k=dict(COMBO="Whirling Blades, Viper Strike, Viper's Bite, Dagger Stab x2",CLEAR='Fire Trap, Dagger Stab x4',W=.5); T=fit('+500 to Spirit\n+200 to all Attributes',tempfile.mkdtemp()+'/x.xml'); x=open(T,encoding='utf8').read()
    x=x.replace('<Skills ','<Tree activeSpec="1"><Spec ascendClassId="2" ascendancyInternalId="Shadow2" classId="4" classInternalId="4" nodes="" treeVersion="1_0"/></Tree>\n<Skills ',1).replace('<ItemSet ','<Item id="4">Rarity: RARE\nTest Gloves\nGauze Wraps\nImplicits: 0\n+10 to maximum Life</Item>\n<ItemSet ',1).replace('</ItemSet>','<Slot name="Gloves" itemId="4"/></ItemSet>',1); open(T,'w',encoding='utf8').write(x); b,_=buffs(T,2,GEM=8,**k); n=[y['skill'] for y in b]; assert 'Jagged Edge' in n and 'Withering Presence' in n,n # one before and one after the buffs that bring a second skill along
    e=priority(T,GEM=8,NEW='Jagged Edge',ADD='Jagged Edge',FINAL='Fire Trap=Magnified Area I',**k); assert sorted(y['kind'] for y in e)==['on','sup'] and max(y['boss'] for y in e)>.01,e
    a=ascend(T,**k); q=shopping(T,k['COMBO'],k['CLEAR'],.5,2); r=q['runes']; u=sorted(x['name'] for x in shopping(T,k['COMBO'],k['CLEAR'],.5,3)['uniques']); assert u and u==sorted(x['name'] for x in q['uniques']),'the shares do not see the same uniques'
    assert b and all(max(x['boss'],x['pack'],x['life'])>0 for x in b) and sum(x['points'] for x in a)<=8 and a and a[0]['boss']+a[0]['pack']+a[0]['life']>0 and r and all(max(x['dmg'],x['life'])>0 for x in r),(b,a,r)
    return 'buffs %s, ascendancy %s, %d runes'%([x['skill'] for x in b],[x['name'] for x in a],len(r))
def wish(_): # skills you ask for are in the answer, and one only stays new if it earns its place
    b,p=pick(H+'/test_build.xml',None,None,None,['Shroud'],1); assert 'Shroud' in names(b[0]) and 'Shroud' in names(p[0]),(b,p); return 'with Shroud: %s / %s'%(b,p)
C=['Fire Trap, Concussive Trap x2, Dagger Stab x4','Freezing Mark, Freezing Trap x2, Concussive Trap x2, Dagger Stab x4','Fire Trap, Dodge 1.5, Dagger Stab x4, dodge 1 sec','Dagger Stab x4, Dodge 2s','Fire Trap, Dagger Stab x20, Dodge 3s','Shroud, Fire Trap, Dagger Stab x4','Dagger Stab x4, Shroud','Shroud, Fire Trap x2, Dagger Stab x4','Pestilent Volley, Fire Trap, Dagger Stab x4',"Viper Strike, Viper's Bite, Dagger Stab"]
if __name__=='__main__':
    bad=0; os.chdir(tempfile.gettempdir()) # it has to work from any folder
    with ThreadPoolExecutor(max(2,min(8,(os.cpu_count() or 4)//2))) as ex:
        for f,j in [(f,ex.submit(f,x)) for f,x in [(finder,0),(wish,0),(gems,0),(extras,0),(audit,0)]+[(agree,i) for i in(1,2,3,4,5)]+[(rules,c) for c in C]]:
            try: print('ok  ',j.result())
            except (Exception,SystemExit) as e: bad+=1; print('FAIL',f.__name__,str(e)[-300:])
    raise SystemExit(bad and '%d checks failed'%bad)
