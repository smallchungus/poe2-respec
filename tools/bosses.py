"""What bosses throw at you, counted in gamedata/. The math takes these numbers from respec/lua/rules.lua, and tests/test_gamedata.py checks that they still fit after a patch. Run: python tools/bosses.py"""
import os,re; G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/gamedata/'; TYPES=('Physical','Fire','Cold','Lightning','Chaos')
def records(f): return open(G+f+'.txt',encoding='utf8').read().split('\n\n')
def attack(t):
    """How much one skill of a monster deals of each type, 1 for a plain hit. Whether it cannot be blocked: those are the ones with a red flash, which nobody can evade either. And whether the size is known, which it is not for spells."""
    kinds=re.search(r'^  types: (.*)',t,re.M); kinds=kinds[1].split(', ') if kinds else []; first=t.split('\n  part 2:')[0]
    if not {'Hit','Attack'}&{*kinds} or 'base_deal_no_damage' in first: return
    d=dict.fromkeys(TYPES,0.); known='Attack' in kinds
    if known: d['Physical']=float((re.search(r'damage %: ([\d.]+)',first) or (0,100))[1])/100
    else:
        for a,b,k in re.findall(r'Deals ([\d.]+) to ([\d.]+) (\w+) Damage',first): d[k]+=float(a)+float(b)
        d={k:v/(sum(d.values()) or 1) for k,v in d.items()}
    if not sum(d.values()): return
    for k in TYPES:
        to=[(float(v)/100,x) for v,x in re.findall(r'"Converts ([\d.]+)%% of %s damage to (\w+) damage"'%k,first)]; was=d[k]; fit=1/max(1,sum(v for v,_ in to))
        for v,x in to: d[x]+=was*v*fit; d[k]-=was*v*fit
    return d,'base_cannot_be_blocked = yes' in t,known
def bosses():
    """The attacks of every boss that has an area of its own, and how hard it hits."""
    skills={m[1]:t for t in records('monster_skills') for m in[re.match(r'MONSTER SKILL .*\[(.*)\]',t)] if m}; out=[]
    for t in records('monsters'):
        s=re.search(r'skills: (.*)',t)
        if s and t.split('\n')[0].endswith(' boss') and '  boss of: ' in t:
            l=[x for x in(attack(skills[k]) for k in s[1].split(', ') if k in skills) if x]
            if l: out.append((t.split(' [')[0][8:],float(re.search(r'damage (\d+)%',t)[1])/100,l))
    return out
def count():
    """Every boss counts the same, and so does every attack of it, since nothing says how often it uses which."""
    B=bosses(); mean=lambda l:sum(l)/len(l); size=lambda x:sum(x[0].values())
    return len(B),{k:mean([mean([x[0][k]/size(x) for x in l]) for _,_,l in B]) for k in TYPES},mean([sum(size(x) for x in l if x[1])/sum(map(size,l)) for _,_,l in B]),mean([hard*mean([size(x) for x in l if x[2]]) for _,hard,l in B if any(x[2] for x in l)])
if __name__=='__main__':
    n,types,red,size=count(); print('%d bosses. Of their damage: %s.\n%.1f%% of it comes with a red flash. An attack is %.2f times the hit of a plain monster.'%(n,', '.join('%.1f%% %s'%(v*100,k) for k,v in types.items()),red*100,size))
