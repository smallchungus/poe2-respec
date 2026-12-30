"""python check_game.py [GAME FOLDER] : are Path of Building's numbers still the ones in the game on this computer? Needs Node, takes about 20 seconds. Run it after a game patch.
It reads the installed game's own tables, changes nothing there, and compares damage, cooldowns, uses, every other number of every gem at every level, the game's constants, and the rule texts that rules.lua reads.
What is not in those files: the code that plays a fight out, which runs on the game's servers. Only a recording shows that, see damage.py."""
import collections,json,os,re,shutil,subprocess,sys
from optimize import H,lua
GAME=sys.argv[1] if len(sys.argv)>1 else r'C:\Program Files (x86)\Steam\steamapps\common\Path of Exile 2'
TABLES={'Stats':'Id','GameConstants':'Id Value Divisor','KeywordPopups':'Id Definition','GrantedEffects':'Id StatSet AdditionalStatSets','GrantedEffectsPerLevel':'GrantedEffect Level StoredUses Cooldown',
    'GrantedEffectStatSets':'Id ImplicitStats ConstantStats ConstantStatsValues','GrantedEffectStatSetsPerLevel':'StatSet GemLevel BaseMultiplier AdditionalStats AdditionalStatsValues'}
def export(d): # SnosMe's reader for the game's files, https://github.com/SnosMe/poe-dat-viewer
    os.makedirs(d,exist_ok=True); json.dump({'steam':GAME,'translations':['English'],'files':[],'tables':[{'name':n,'columns':c.split()} for n,c in TABLES.items()]},open(d+'/config.json','w'))
    if not os.path.isdir(d+'/node_modules/pathofexile-dat'): open(d+'/package.json','w').write('{}'); subprocess.run([shutil.which('npm'),'install','--ignore-scripts','--silent','pathofexile-dat@16.1.1'],cwd=d,check=True)
    subprocess.run([shutil.which('node'),'node_modules/pathofexile-dat/dist/cli/run.js'],cwd=d,check=True,stdout=subprocess.DEVNULL)
    return {n:json.load(open('%s/tables/English/%s.json'%(d,n),encoding='utf8')) for n in TABLES}
def compare(T,P): # T the game's tables, P what Path of Building has. Returns how much was compared, and every difference
    stat=[x['Id'] for x in T['Stats']]; n=collections.Counter(); bad=[]; sets,levels=collections.defaultdict(dict),collections.defaultdict(dict)
    for r in T['GrantedEffectStatSetsPerLevel']: sets[r['StatSet']][str(r['GemLevel'])]=r
    for r in T['GrantedEffectsPerLevel']: levels[r['GrantedEffect']][str(r['Level'])]=r
    def same(what,a,b): n['numbers']+=1; return abs((a or 0)-(b or 0))<1e-3 or bad.append('%s: Path of Building %s, game %s'%(what,a,b))
    const={x['Id'].strip():x['Value']/(x['Divisor'] or 1) for x in T['GameConstants']}
    for k,v in P['const'].items(): same(k,v,const.get(k.strip()))
    clean=lambda t:' '.join((t or '').split()); text={x['Id']:clean(x['Definition']) for x in T['KeywordPopups']}
    for k in set(re.findall(r'read\("(\w+)"',open(H+'/rules.lua',encoding='utf8').read())): n['rule texts']+=1; clean(P['texts'].get(k))==text.get(k) or bad.append('the text about %s: %s'%(k,text.get(k)))
    for i,g in enumerate(T['GrantedEffects']):
        p=P['skills'].get(g['Id'])
        if not p: continue
        n['gems']+=1; left=[x for x in [g['StatSet'],*(g['AdditionalStatSets'] or [])] if x is not None]
        for x in p['sets']: # one part of a skill. Path of Building may leave parts out, so take the game's part that fits best. It also copies what a part takes over from the first one, so more than the game lists is fine
            have=dict(x['const']); parts=[]
            for s in left: c={stat[a]:b for a,b in zip(T['GrantedEffectStatSets'][s]['ConstantStats'],T['GrantedEffectStatSets'][s]['ConstantStatsValues'])}; parts.append((sum(have.get(k)!=v for k,v in c.items()),sum(k not in c for k in have),s,c))
            if not parts: n['parts not compared']+=1; continue
            *_,s,c=min(parts,key=lambda y:y[:2]); left.remove(s)
            for k,v in c.items(): same(g['Id']+' '+k,have.get(k),v)
            for l,a in (x['levels'].items() if isinstance(x['levels'],dict) else ()):
                r=sets[s].get(l); r and a.get('mult') and same('%s level %s damage'%(g['Id'],l),a['mult'],1+r['BaseMultiplier']/1e4); vals=dict(zip(x['stats'],a['vals']))
                for k,v in zip(r['AdditionalStats'],r['AdditionalStatsValues']) if r else (): same('%s level %s %s'%(g['Id'],l,stat[k]),vals.get(stat[k]),v)
        for l,a in (p['levels'].items() if isinstance(p['levels'],dict) else ()):
            r=levels[i].get(l); r and (same('%s level %s cooldown'%(g['Id'],l),a['cd'],r['Cooldown']/1000),same('%s level %s uses'%(g['Id'],l),a['uses'],r['StoredUses']))
    return n,bad
if __name__=='__main__':
    d=H+'/out/game'; T=export(d); lua('game.lua',OUT=d+'/pob.json'); n,bad=compare(T,json.load(open(d+'/pob.json',encoding='utf8')))
    print('compared: '+', '.join('%d %s'%(v,k) for k,v in n.items())); print('\n'.join(bad[:40]) or 'all the same'); raise SystemExit(bool(bad))
