"""Turns the answers into lists a player can follow: gems, gear, keys, searches for the trade site and for vendors."""
import base64,gzip,json,math,re,urllib.parse
from ask import ROOM,names
CALLED={'Weapon 1':'Main hand','Weapon 2':'Off hand','Weapon 1 Swap':'Second weapon set'} # the places where weapons go, in words
def gains(d):
    """More than twice as much means that the combo is built on it. Without it you would press something else, so that number would say too much."""
    return 'your combo needs it' if max(d.get('boss',0),d.get('pack',0))>1 else ', '.join('%s %+.0f%%'%(n,d[k]*100) for k,n in(('boss','boss'),('pack','packs'),('life','life')) if abs(d.get(k,0))>=.005)
def played(d):
    """The presses that go with an ascendancy set or a weapon, if they are other ones than now."""
    return [[dict(boss='a boss').get(k,k),x] for k,x in zip(('boss','packs'),d.get('press') or ()) if x]
def rises(A):
    """What to do with ascendancy points, as (when, what, gain). A plan from an older version has none of this."""
    if not isinstance(A,dict): return []
    end=max((d['for'] for d in A['plan']),default=0)
    say=lambda d:'Now' if d['v']>=.02 and d['for']==A['used'] else 'All %d points'%end if d['for']==end else 'Next 2 points'
    return [(say(d),d['take'].replace('Target: ',''),gains(d)) for d in A['plan']]+[('%s would be stronger'%d['name'],', '.join(d['big']),gains(d)) for d in A['others'] if d['gap']>.03]
def trade(league,level,dps=0,**what):
    """A link to the official trade site for things you can use at this level, and weapons with at least so much damage per second. The last part of such a link is the search itself, zipped."""
    q={'status':{'option':'securable'},**what,'filters':{'req_filters':{'filters':{'lvl':{'max':level}}},**({'equipment_filters':{'filters':{'dps':{'min':dps}}}} if dps else {})}}
    return 'https://www.pathofexile.com/trade2/search/poe2/%s/%s'%(urllib.parse.quote(league),base64.urlsafe_b64encode(b'\x1f\x8b\x08'+bytes(6)+b'\3'+gzip.compress(json.dumps(q,separators=(',',':')).encode())[10:]).decode().rstrip('='))
def inside(n): a,_,b=n.partition(' ('); return a,b.rstrip(')') # "Blasphemy (Despair)" is one gem with a Curse in it
def keys(use,kind):
    """Which key for which skill: the stab you use most under your left hand's rest, on the mouse, and what you press once in a while around WASD."""
    free=['Left mouse','Right mouse','Q','E','R','T','F','Middle mouse']; out={}
    for k,at in(('melee',('Left mouse','Right mouse')),('other',('Right mouse','Left mouse')),('stealth',('Q',)),('trap',('E','R','T','F'))):
        for n in use:
            if kind.get(n,'other')==k and n not in out: x=next((x for x in(*at,*free[2:],*free) if x in free),None); x and (free.remove(x),out.update({n:x}))
    return sorted(([x,n] for n,x in out.items()),key=lambda x:['Left mouse','Right mouse','Middle mouse','Q','E','R','T','F'].index(x[0]))
def gemlist(R,level,league):
    """One entry for each skill you press: what goes in it, and what of that you still have to get."""
    use=names(R['boss'],R['pack']); idle=[(s,n) for n,s in R['idle']]; spare=idle+[(s,n) for n,(ss,on) in R['have'].items() if n not in use and not on for s in ss]; out=[]
    for n in use:
        every,add,b,p=R['sup'].get(n) or (','.join(R['have'].get(n,([],))[0]),'',0,0); t=[]
        for x in filter(None,every.split(',')): src=next((k for k in spare if k[0]==x),None) if x in add.split(',') else None; src and spare.remove(src); t.append([x,'from '+src[1] if src else 'new' if x in add.split(',') else 'idle' if (x,n) in idle else ''])
        out.append(dict(skill=n,new=R['new'][n][0] if n in R['new'] else None,up=R['raised'].get(n) if not R['steps'] or (n,'up') in [(d['skill'],d['kind']) for d in R['steps']] else None,free=len(t)<ROOM.get(n,2),url=trade(league,level,type=n) if league and n in R['new'] else None,sup=t,boss=b,pack=p))
    kind={(d['skill'],x[0]):x[1] for d in out for x in d['sup']}; todo=[dict(text='Cut '+d['skill'],gain='',note='Uncut skill gem, level %d or higher'%d['new'],url=d['url']) for d in out if d['new']]+[dict(text='Take %s out of %s'%x,gain='mana',note='It empties your mana flask, one drink for every use',url=None) for x in R['drop']]
    for d in R['steps']:
        src=kind.get((d['skill'],d['what']),''); g=gains(d) or 'small'
        if d['kind']=='sup': todo.append(dict(text='%s in %s'%(d['what'],d['skill']),gain=g,note='. '.join(x for x in('Move it '+src if src.startswith('from ') else '','%s then costs life, not mana'%d['skill'] if d['what']=='Lifetap' else '') if x),url=None))
        elif d['kind']=='up': todo.append(dict(text='Raise %s from %d to %s'%(d['skill'],R['raised'][d['skill']][0],d['what']),gain=g,note='Uncut spirit gem' if d['skill'] in [b['skill'] for b in R['buffs']] else 'Uncut skill gem, level %s'%d['what'],url=None))
        else: n,c=inside(d['skill']); todo.append(dict(text='Cut %s%s and turn it on'%(n,c and ', put %s in it'%c),gain=g,note='Uncut spirit gem, level %s'%d['what']+(c and ', and an uncut skill gem for %s'%c)+('. Turn off '+', '.join(R['off']) if R['off'] else ''),url=trade(league,level,type=n) if league else None))
        if d['boss']+d['pack']<-.005 and d is not R['steps'][-1]: todo[-1]['note']='. '.join(filter(None,[todo[-1]['note'],'Pays off with the next one']))
    return dict(list=out,todo=todo,buffs=[dict(d,gain=gains(d['now'] or d)) for d in R['buffs']],more=R.get('more') and dict(R['more'],gain=gains(R['more'])),unused=[n for n,(_,on) in R['have'].items() if n not in use and not on])
def joined(shop,fit):
    """The lines and runes, with the weapons, armour and uniques that were judged with a combo of their own."""
    mine={d['name'] for d in fit['uniques']}; return {**shop,**fit,'uniques':fit['uniques']+[d for d in shop['uniques'] if d['name'] not in mine]}
def socketed(shop,level,league,pct):
    """The jewel to look for: the colour whose two best lines bring the most, and how far the nearest empty socket is from your tree."""
    J={}
    for d in shop.get('jewels') or []: J.setdefault(d['slot'],[]).append(d)
    if not J or not shop.get('socket'): return None
    name,L=max(((n,l[:2]) for n,l in J.items()),key=lambda x:sum(d['v'] for d in x[1])); far,near=shop['socket']
    return dict(name=name,want=[[d['text'],pct(d)] for d in L],gain=pct(dict(dmg=math.prod(1+d['dmg'] for d in L)-1,life=math.prod(1+d['life'] for d in L)-1)),far=far,near=near,url=trade(league,level,type=name) if league else None,
        why='It goes in the empty socket %s.'%('you have' if far<1 else 'next to %s, %d point%s away'%(near,far,'s'*(far>1))))
def rates(shop,buff=None):
    """What a stat is worth on this build, a line each: movement speed next to damage and life, how much of the others is as good as 1 physical damage or 50 life, what 10% more gives, and what gives nothing."""
    W=shop.get('worth') or []; f=lambda v:'%.1f'%v if v<9.95 else '%d'%round(v,-1 if v>=100 else 0); out=[]
    for kind,by,base,n,named in(('hit','dmg','Physical',1,'1 physical damage on attacks'),('life','life','Life',50,'50 life')):
        L=[(d[by]/d['n'],d['what']) for d in W if d['kind']==kind]; one=dict((b,a) for a,b in L).get(base,0)
        if one>1e-6: out.append(' = '.join([named]+[f(n*one/a)+'%'*('resistance' in b)+' '+b.lower() for a,b in sorted(L,reverse=True) if b!=base and a*n*200>one]))
    v={d['what']:d.get('v',0)/d['n'] for d in W}; m=v.get('Movement speed',0)
    if m>1e-6 and min(v.get(k,0) for k in('Physical','Life'))>1e-6: out.insert(0,'10%% movement speed = %s physical damage = %s life, on packs only'%(f(10*m/v['Physical']),f(10*m/v['Life'])))
    more=sorted((d for d in W if d['kind']=='more'),key=lambda d:-d['dmg']); good=['%s %+.1f%%'%(d['what'].lower(),(math.exp(d['dmg'])-1)*100) for d in more if d['dmg']>.0005]; bad=[d['what'].lower() for d in more if d['dmg']<=.0005]
    if good: out.append('Damage from 10% more: '+', '.join(good))
    if buff: out.append('%d more Spirit = %s (%s)'%(buff['spirit'],buff['skill'],buff['gain']))
    if good and bad: out.append('Nothing for you: '+', '.join(bad))
    return out
def every(shop):
    """Every line that gear can have at your level with what its best roll gives you, on the piece where it gives most, then every rune the same way, and the lines that change nothing."""
    gain=lambda d:', '.join('%+.1f%% %s'%(d[k]*100,k.replace('dmg','damage')) for k in('dmg','life') if abs(d[k])>=.0005) or 'less than 0.1%'; L,R={},{}
    for d in sorted([*shop['lines'],*shop.get('small',[])],key=lambda d:-d['v']): L.setdefault(re.sub(r'[\d.]+','#',d['text']),d)
    for d in sorted(shop['runes'],key=lambda d:-d['v']): R.setdefault(d['name'],d)
    none=dict.fromkeys(re.sub(r'(# to )?#','#',re.sub(r'[\d.]+','#',x.split(' // ',1)[1] if re.match(r'(Weapon \d|Body|Gloves|Boots|Helmet|Ring|Amulet|Belt|Jewel)[\w ]* // ',x) else x)) for x in shop.get('dull',[]))
    return dict(every=['%s (%s): %s'%(d['text'],CALLED.get(d['slot'],d['slot']).lower(),gain(d)) for d in L.values()],everyrune=['%s (%s), %s: %s'%(d['name'],CALLED.get(d['slot'],d['slot']).lower(),d['text'],gain(d)) for d in R.values()],none=[x for x in none if x not in L])
def gearlist(shop,level,league,more=None):
    """What to look for on each piece of gear, runes for its sockets, a jewel, and uniques you can wear now. Each with what it adds. "more" is the next buff, for when you find more Spirit."""
    pct=lambda d:' '.join(f for v,f in((d['dmg'],'%+.0f%% damage'%(d['dmg']*100)),(d['life'],'%+.0f%% life'%(d['life']*100))) if abs(v)>=.005); called=CALLED
    same={} # boots, helmet and body armour often want the same lines
    for s in dict.fromkeys(d['slot'] for d in shop['lines']): same.setdefault(tuple((d['text'],pct(d)) for d in [d for d in shop['lines'] if d['slot']==s and max(d['dmg'],d['life'])>=.03][:2]),[]).append(called.get(s,s))
    q=[]; runes={}; now={(d['slot'],d['name']):d for d in shop['runes']}; free=[] # a rune that takes the place of another one is worth what it gives more than that one
    for d in shop['runes']: o=now.get((d['slot'],d.get('was'))); free.append(dict(d,**{k:d[k]-o[k] for k in('v','dmg','life')}) if o else d)
    for d in sorted(shop['uniques'],key=lambda d:-d['v']-d['dmg']/2): len(q)<5 and sum(x['slot']==d['slot'] for x in q)<2 and q.append(d) # damage counts a bit more here, since that is what people look for in a unique
    for s in dict.fromkeys(d['slot'] for d in free): # the best rune for damage and the best one for life, for each piece
        mine=[d for d in free if d['slot']==s and not d.get('bought')]
        for d in {d['name']:d for k in('dmg','life') for d in sorted(mine,key=lambda d:-d[k])[:1] if d[k]>.035}.values(): runes.setdefault((d['name'],d['text']),[]).append((d['empty']<1,called.get(s,s),pct(d),d.get('was') or ''))
    special=[] # the best one for each piece. One of each, since that is all you can wear
    for d in sorted(free,key=lambda d:-d['v']): d.get('bought') and d['v']>.02 and not any(d['name']==x['name'] or d['slot']==x['slot'] for x in special) and special.append(d)
    kind={}
    for d in sorted(shop.get('bases',[]),key=lambda d:-d['v']): d['v']>.02 and kind.setdefault(d['slot'],d) # less than that is lost with the first line that is worse than yours
    # what makes a thing you have better. Common currency only, the most for it first
    cheap=[dict(name=d['orb'],on=d['on'],gain=pct(d),why='One more socket, for '+' and '.join(d['sup']),v=d['v']) for d in shop.get('deeper',[])]+[dict(name="Gemcutter's Prism" if d['kind']=='gem' else "Blacksmith's Whetstone",on=called.get(d['on'],d['on']),gain=pct(d),why='Up to 20% quality',v=d['v']) for d in shop.get('finer',[]) if level>=(12 if d['kind']=='gem' else 5)]
    fit={} # the best kind of armour for each piece, if it is not the one you wear
    for d in shop.get('armour',[]): fit.setdefault(d['slot'],d)
    return dict(**every(shop),worth=rates(shop,more),special=[dict(name=d['name'],text=d['text'],gain=pct(d),**spots([(d['empty']<1,called.get(d['slot'],d['slot']),'',d.get('was') or '')])) for d in special],jewel=socketed(shop,level,league,pct),cheap=[d for d in sorted(cheap,key=lambda d:-d['v']) if d['v']>.01][:4],bases=[dict(name=d['name'],slot=called.get(d['slot'],d['slot']),gain=gains(d),why=d['why'],play=played(d),beat='Only from %d damage per second up. Yours has %d.'%(math.ceil(d['dps']),d['own']),url=trade(league,level,math.ceil(d['dps']),type=d['name']) if league else None) for d in kind.values()],armour=[dict(slot=d['slot'],kind=' and '.join(d['kind'].split('/')),name=d['name'],gain='' if d['own'] or d['v']<.01 else pct(d)) for d in fit.values()],search=vendor(shop),lines=[dict(slot=', '.join(v),want=k) for k,v in same.items() if k],runes=[dict(name=n,text=t,gain=sorted(v)[0][2],**spots(sorted(v))) for (n,t),v in sorted(runes.items(),key=lambda x:sorted(x[1]))],uniques=[dict(name=d['name'],slot=called.get(d['slot'],d['slot']),gain=pct(d),why=d['line'],url=trade(league,level,name=d['name'],type=d['base']) if league else None) for d in q])
def atleast(n):
    """A search pattern for numbers from about n up. Rounded down to the first digit of n, to keep it short. A longer number is found by its last digits."""
    n=str(max(1,int(n))); k=len(n); return r'\d'*k if n[0]=='1' else '(%s|%s)'%(('9' if n[0]=='9' else '[%s-9]'%n[0])+r'\d'*(k-1),r'\d'*(k+1))
def vendor(shop):
    """What to paste in a vendor's search box, so that things with a line you want light up. A line counts from about 60% of the best roll at your level. The game reads each line of an item by itself, upper and lower case are the same, and the box takes 250 letters."""
    out=[]; kinds='|'.join(dict(Warstaff='quarterst',Staff='sta',Focus='foci',Shield='tower|targe|crest').get(k,k.lower()) for k in shop.get('kinds',[]))
    for what,weapon in(('Weapons',True),('Armour and jewellery',False)):
        top='"s: (%s)" '%kinds if weapon and kinds else ''; every={d['name'].lower():d['name'].lower() for d in shop.get('bases',[]) if weapon and d['v']>.01}
        for d in shop['lines']:
            t=d['text'].lower(); n=list(re.finditer(r'\d+(\.\d+)?',t)); adds=t.startswith('adds')
            if d['slot'].startswith('Weapon')!=weapon or d['v']<.025 or len(n)!=1+adds: continue # two numbers are two lines on the item, and each has its own entry
            rest=('to ' if adds else '')+'%s'+re.sub(r'([+().*?|])',r'\\\1',t[n[-1].end():]).replace('%','%%'); s='|'.join([*every.values(),rest%atleast(float(n[-1][0])*.6)])
            if rest not in every and len(top)+len(s)+2<=250: every[rest]=rest%atleast(float(n[-1][0])*.6)
        if every: out.append([what,top+'"'+'|'.join(every.values())+'"'])
    return out
def spots(v): return dict(empty=[s for no,s,_,was in v if not no],slots=[s for no,s,_,was in v if no and not was],swap=[[s,was] for no,s,_,was in v if no and was])
def fits(d): return '. '.join([t+', '.join(x) for t,x in(('Empty socket: ',d['empty']),('Needs a socket first: ',d['slots'])) if x]+['%s: in place of %s'%tuple(x) for x in d.get('swap') or []])
def wished(d): return 'Without %s on %s: %s. Damage %+.0f%%'%(d['skill'],d['on'],d['combo'],d['gain']*100)
def told(C):
    """The same lists as text, for the written plan."""
    g,i=C.get('gems'),C.get('gear'); L={}
    if g: L['Gems to get and move']=['%s%s: %s'%(d['skill'],' (new, uncut skill gem level %d or higher)'%d['new'] if d['new'] else ' (raise it from level %d to %d)'%tuple(d['up']) if d.get('up') else '',', '.join(x+(' (%s)'%dict(idle='does nothing here').get(s,s) if s else '') for x,s in d['sup']) or 'no support gems') for d in g['list']]+(['Not pressed any more: '+', '.join(g['unused'])] if g['unused'] else [])
    if g and g.get('todo'): L['Do these in order']=['%d. %s%s%s'%(k,d['text'],': '+d['gain'] if d['gain'] else '','. '+d['note'] if d['note'] else '') for k,d in enumerate(g['todo'],1)]
    if g and g.get('buffs'): L['Buffs to keep on']=['%s (%d of your %d Spirit): %s'%(d['skill'],d['spirit'],d['free'],d['gain']) for d in g['buffs']]
    if C.get('asc'): L['Ascendancy points']=['%s: %s. %s'%(t,x,g or 'nothing the math can see') for t,x,g in rises(C['asc'])]+['Every set of %s was tried too. Its best with %d points is %s: %s'%(d['name'],d['for'],', '.join(d['big']),gains(d) or 'no change') for d in C['asc']['others'] if d['gap']<=.03]+['With all of %s, press on %s: %s'%(d['name'],*x) for d in C['asc']['plan'][-1:] for x in played(d)]+['Not in the math: '+m for m in dict.fromkeys(d['miss'] for d in C['asc']['plan']+C['asc']['others'] if d['miss'])]
    if C.get('wish'): L['What your wish costs']=[wished(d) for d in C['wish']]
    if i: L['Items to look for']=['Better kind of weapon: %s, %s: %s%s'%(d['name'],d['slot'].lower(),d['gain'],'. '.join(['',*filter(None,[d.get('beat','With the same lines as yours')[:-1],d['why']]),*('Then press on %s: %s'%tuple(x) for x in d.get('play') or [])])) for d in i.get('bases') or []]+['%s: %s'%(d['slot'],'look for %s, like %s (%s)'%(d['kind'],d['name'],d['gain']) if d['gain'] else 'the kind you wear is right') for d in i.get('armour') or []]+['%s: %s'%(d['slot'],'; '.join('%s (%s)'%tuple(x) for x in d['want'])) for d in i['lines']]+['%s: %s (%s each). %s'%(d['name'],d['text'],d['gain'],fits(d)) for d in i.get('runes') or []]+['From the Currency Exchange: %s, %s: %s. %s'%(d['name'],d['text'],d['gain'],fits(d)) for d in i.get('special') or []]+['Jewel: %s with %s. %s'%(d['name'],' and '.join('%s (%s)'%tuple(x) for x in d['want']),d['why']) for d in [i.get('jewel')] if d]+['Unique: %s, %s. %s'%(d['name'],d['slot'],d['gain']) for d in i['uniques']]
    if i and i.get('search'): L['Paste this in the search box of a vendor']=['%s: %s'%tuple(x) for x in i['search']]
    if i and i.get('every'): L['What every stat on gear gives you']=i['every']; L['What every rune gives you']=i['everyrune']; L['What changes nothing in your score']=['; '.join(i['none']),'Most of that does not fit this build. What the math does not read at all is listed on https://github.com/smallchungus/poe2-respec/blob/main/docs/rules/gear.md']
    if C.get('later'): L['Late game']=['%s: %s'%tuple(x) for x in C['later']]
    return L
SAYS=(('Magnitude of Poison','Poison a second'),('Poison Duration','Poison lasts'),('Impale Magnitude','Each Impale'),('Critical Damage','Crit damage'),('Critical Hit Chance','Crit chance'),('Evasion','Evasion'),('Energy Shield','Energy Shield'),('Armour','Armour'),('taken from Mana','Hit taken by mana'),('Mana Regeneration','Mana back a second'),('maximum Life','Life'),('maximum Mana','Mana'),('Movement Speed','Movement speed'),('Stun Threshold','Stun threshold'),('Ailment Threshold','Ailment threshold'),('Spirit','Spirit'),*[(x+' Resistance',x+' resistance') for x in('Fire','Cold','Lightning','Chaos')],*[(x,x) for x in('Strength','Dexterity','Intelligence')],('Damage','One '))
def lines(text,d):
    """Every line of a passive, with the number behind it for this character."""
    for l in text.split(' / '):
        if d and l.replace('\n',' ') in d['dead']: yield l,'not counted'; continue
        k=next((k for w,k in SAYS if w in l),None); s=next((s for s in d['stats'] if s[0]==k or k=='One ' and s[0].startswith(k)),None) if d and k else None; yield l,(s[0]+' ' if k=='One ' else '')+'%s \u2192 %s'%tuple(s[1:]) if s else ''
def changes(d):
    """What a step does in the end: [what, before and after, percent]."""
    return [[t,f%d[k][0]+' \u2192 '+f%d[k][1] if '.' in f else format(round(d[k][0]),',')+' \u2192 '+format(round(d[k][1]),','),(d[k][1]/d[k][0]-1)*100] for k,t,f in(('boss','Boss damage','%d'),('pack','Packs a minute','%.1f'),('life','Effective life','%d')) if d.get(k) and d[k][0]>0 and abs(d[k][1]/d[k][0]-1)>=.005]
