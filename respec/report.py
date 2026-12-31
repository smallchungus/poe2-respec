"""Writes the finished plan as plan.md and plan.html."""
import html,re
from concurrent.futures import ThreadPoolExecutor
from advice import changes,told
from calc import lua
def page(L,svg,path):
    """The same plan as one web page: picture on top, then the text of plan.md."""
    o=[];end=''
    for l in L:
        t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',html.escape(l)); k=re.match(r'\d+\. |- |\| |#+ ',l); k=k[0] if k else ''
        want='ol' if k[:1].isdigit() else {'- ':'ul','| ':'table'}.get(k,'')
        if l.startswith('|--') or (not l and end!='table'): continue
        if want!=end: o+=['</%s>'%end]*bool(end)+['<%s>'%want]*bool(want); end=want
        if want=='table': o.append('<tr>'+''.join('<td>%s</td>'%c.strip() for c in t.strip('|').split('|'))+'</tr>')
        elif want: o.append('<li>'+t[len(k):]+'</li>')
        elif k: o.append('<h%d>%s</h%d>'%(len(k)-1,t[len(k):],len(k)-1))
        elif l: o.append('<p>'+t+'</p>')
    if end: o.append('</%s>'%end)
    open(path,'w',encoding='utf8').write('<!doctype html><html lang="en"><meta charset="utf-8"><title>PoE2 Respec plan</title><style>body{background:#12141a;color:#e8e6e0;font:17px/1.5 system-ui,sans-serif;max-width:1100px;margin:auto;padding:16px}svg{width:100%;height:auto;max-height:85vh}td{padding:4px 24px 4px 0}h1,h2{color:#d8b45a}li{margin:6px 0}</style>'+(open(svg,encoding='utf8').read() if svg else '')+'\n'.join(o)+'<p><small>Scores come from Path of Building Community. This product isn\'t affiliated with or endorsed by Grinding Gear Games in any way.</small></p></html>')
def scores(O,IN,a,p):
    """Scores the saved plan once more: before and after without enemy resistance, after, and that on packs. Nothing if there is no skill to go by."""
    if not (IN.endswith('.xml') or a.skill or a.combo or a.clear): return []
    sk=p['skills'][0]['name']
    sc=lambda f,r=None,clear=not a.combo:[float(v) for v in re.search(r'SCORE [^|]*\|(.*)',lua('rescore.lua',IN=f,SKILL=None if a.combo or a.clear else sk,COMBO=None if clear else a.combo,CLEAR=a.clear if clear else None,RES=r))[1].split('|')]
    with ThreadPoolExecutor(4) as ex: return list(ex.map(lambda t:sc(*t),((IN,0),(O+'/plan.xml',0),(O+'/plan.xml',None))+((O+'/plan.xml',None,True),)*bool(a.combo and a.clear)))
def report(O,IN,a,p,steps,each,nxt,C,gaps,walk,find,pic,nums=None):
    """Writes down everything there is to say about the plan. nums: what scores() says about it."""
    nums=scores(O,IN,a,p) if nums is None else nums; w=[]
    if nums:
        b0,n0,n1,*n2=nums; got=p['skills'][0]['after']; w+=['The saved build gives %.4g when it is opened again, and the plan said %.4g. Something is worked out in two ways, so please report it.'%x for x in [(n1[0],got)]+[(n[0],p['skills'][1]['after']) for n in n2] if abs(x[0]/x[1]-1)>.02]; p['dmg0']=n0[0]/max(b0[0],1)-1
        if not a.clear and p['dmg']>.05 and p['dmg0']<p['dmg']*.6: w.append('Most of the damage gain is resistance penetration. If curses or exposure already lower enemy resistance, expect about %+.0f%%, not %+.0f%%.'%(p['dmg0']*100,p['dmg']*100))
    if p.get('impale'): w.append('This build uses Impale. Path of Building does not count Impale damage yet, so the real damage is higher, and Impale passives and items look worse here than they are. Fill in the combo you use, and Impale gets counted.')
    pc=lambda k:(p['after'][k]/p['before'][k]-1)*100 if p['before'][k] else 0
    for s in p['skills']: s['name']=s['name'].strip() or 'main skill in the build'
    L=['# %s, level %d'%(p['ascendancy'] or p['class'],p['level']),'',*(['## What to press','','- On a boss: **%s**'%a.combo,'- On packs, while you walk: **%s**'%a.clear+(', then keep using %s'%p['clear']['fill'] if p.get('clear') and p['clear'].get('fill') else ''),''] if a.auto and a.combo and a.clear else []),'Scored skill: '+', '.join('%s (%d%%)'%(s['name'],s['weight']*100) for s in p['skills']),'','| | Change |','|---|---|',*(['| %s | %+.1f%% |'%('Packs per minute' if s['kind']=='pack' else 'Damage on a boss',(s['after']/max(s['before'],1e-9)-1)*100) for s in p['skills']] if a.clear else ['| Damage | %+.1f%% |'%(p['dmg']*100)]),'| Effective life | %+.1f%% |'%pc('ehp'),'| Biggest hit survived | %+.1f%% |'%pc('hit'),'','## Steps','']
    q=p.get('loop')
    if q:
        i=L.index('## Steps'); per=p['skills'][0]
        T=['## Your combo','','%s: %s to %s damage per second.'%(per['name'],format(round(per['before']),','),format(round(per['after']),',')),'']+['- %s: %.0f%% of the damage, %.1f seconds'%(x['name']+(' x%d'%x['n'] if x['n']>1 else ''),x['share']*100,x['time']) for x in q['parts']]
        T+=['- %s pops a burn %d of %d times'%(x['name'],x['pops'],x['n']) for x in q['parts'] if x.get('pops')]+(['- %s pops a freeze, about one freeze every %.0f seconds'%(x['name'],p['thaw']) for x in q['parts'] if x.get('shatters',0)>=.05])
        T+=['- %s out of Stealth: %.1f per loop, worth %.1f normal ones each'%(x['name'],x['amb'],x['boost']) for x in q['parts'] if x.get('amb')]+['- %s makes %.1f Ice Fragments that hit'%(x['name'],x['frags']) for x in q['parts'] if x.get('frags',0)>=.05]
        if q['after']>.005: T.append('- Buffs that start with a freeze: %.0f%% more hit damage on average'%(q['after']*100))
        if q['sick']>.005: T.append('- The enemy is poisoned %.0f%% of the time, so that share of the Impales also explodes'%(q['sick']*100))
        if q['dot']>.005: T.append('- Burn, poison and other damage over time: %.0f%% of the damage'%(q['dot']*100))
        if q['imp']>0: T.append('- Impales taken out: %.0f%% of the damage. You put in %.1f and can take out %.1f per loop'%(q['imp']*100,q['put'],q['want']))
        T.append('- One loop takes %.1f seconds'%q['time']+(', and you dodge for %.1f of that'%q['gap'] if q['gap'] else '')+(', and %.1f of that is waiting for a cooldown. Add something to press'%(q['time']-q['busy']) if q['time']-q['busy']>.05 else ''))
        L[i:i]=T+['']; w.append('The combo score is an estimate: every hit lands'+(' outside your dodge time' if q['gap'] else '')+', buffs, curses and exposure only count from skills you typed or that are always on, one of the three fire projectiles of Concussive Trap is assumed to hit, and Impale and Stealth follow the published rules, not a game test.'+('' if q['gap'] else ' If you have to move away, add that time, like Dodge 2s.'))
        if abs(q['check']-1)>.1: w.append('Played press by press with real dice, this combo does %.0f%% of what the formula says. Trust the number less than usual.'%(q['check']*100))
    k=p.get('clear')
    if k:
        i=L.index('## Steps'); L[i:i]=['## Clearing while you walk','','%s: %.1f to %.1f packs a minute, walking included. A pack takes %.1f seconds.'%(k['name'],k['before'],k['after'],k['kill']),'','One pack, press by press:','']+['- '+x for x in k['log']]+['']
        w.append('Packs per minute is for comparing, not a promise. It assumes packs of 6 to 16 normal monsters of your level, 15 metres apart, some tight and some spread out, that stand still, and that you keep walking while you attack. Curses and exposure you press are left out there.')
    if walk:
        i=L.index('## Steps'); f=walk
        L[i:i]=['## A faster way to clear while you walk','','**%s**'%f['text']+(', then keep using %s until they are dead'%f['fill'] if f['fill'] else ''),'','%.1f packs a minute on your current tree%s. A pack takes %.1f seconds. Every skill in it lets you keep moving.'%(f['best'],', yours does %.1f (%+.0f%%)'%(f['now'],(f['best']/f['now']-1)*100) if f['now'] else '',f['time']),'']+['- Without %s you lose %.0f%%, even with the rest rearranged'%(n,v*100) for n,v in f['adds'] if v<1]+['']
    if find:
        i=L.index('## Steps'); f=find
        L[i:i]=['## A stronger combo from skills you have','','**%s**'%f['text'],'','%s damage per second on your current tree%s. One loop takes %.1f seconds and you stand still for %.0f%% of it%s.'%(format(round(f['best']),','),', yours does %s (%+.0f%%)'%(format(round(f['now']),','),(f['best']/f['now']-1)*100) if f['now'] else '',f['time'],f['still']*100,' (yours: %.0f%%)'%(f['mine']*100) if f['now'] else '. Type what you press, with your dodge time, to get one that fits how you play'),'']+['- Without %s you lose %.0f%%, even with the rest rearranged'%(n,v*100) for n,v in f['adds'] if v<1]+['','The steps below are for '+('the combo you typed' if a.combo else 'one skill')+'. Make a new plan with this combo if you want to play it.','']
    you=lambda d:'' if not d else '. For you: '+'; '.join(['%s %s (%+.1f%%)'%tuple(x) for x in changes(d)] or ['nothing by itself'+(', it is on the way to '+d['to'] if d['to'] else '')])
    L+=['%d. **%s %s**: %s%s%s'%(k,s.title(),n['name'],n['text'],' (%s)'%n['where'] if n['where'] else '',you(each[k-1] if each else None)) for k,(s,n) in enumerate(steps,1)] or ['No change found that beats the current tree.']
    if C:
        for t,x in told(C).items(): L+=['','## '+t,'']+[y if re.match(r'\d+\. ',y) else '- '+y for y in x]
        if nxt: L+=['','## Your next levels','']+['- **%s**: %s%s%s'%(x[1],x[2],' (%s)'%x[4] if x[4] else '',you(each[len(steps)+k] if each else None)) for k,x in enumerate(nxt)]
    if gaps is None: w.append('The check for things the score leaves out did not run.')
    if w: L+=['','## Watch out','']+['- '+x for x in w]
    # ponytail: keyword list, not a real model of what the score misses; extend when a plan drops something useful
    gone=[t for _,n in steps if _=='refund' and '(borrowed' not in n['name'] for t in n['text'].split(' / ') if re.search(r'on you|Threshold|Area of Effect|Duration|Flask|Curse|Regeneration|Charge|Buildup|Magnitude|past \d+ seconds|Speed of|Cooldown',t)]
    if gone: L+=['','## You give up (little or none of this is in the score)','']+['- '+t for t in gone]
    if gaps: L+=['','## Not in the math','','Every line of your passives and gear, and every support gem, was taken off once. These moved nothing in the score, so judge them yourself.','']+[x for why in dict.fromkeys(g[2] for g in gaps) for x in ['### '+why,'']+list(dict.fromkeys('- %s: %s'%(g[0],g[1]) for g in gaps if g[2]==why))+['']]
    if p['locked']: L+=['','## Kept, because the calculator cannot value it','']+['- %s: %s'%(l['name'],l['text']) for l in sorted(p['locked'],key=lambda l:l['name'])]
    open(O+'/plan.md','w',encoding='utf8').write('\n'.join(L)+'\n'); page(L,O+'/plan.svg' if pic else None,O+'/plan.html')
    print('OK %s | %s | dmg %+.1f%% (vs 0 res %s) | ehp %+.1f%% | hit %+.1f%% | %d take %d refund | kept %d | %s'%(p['ascendancy'],p['skills'][0]['name'],p['dmg']*100,'%+.1f%%'%(p['dmg0']*100) if 'dmg0' in p else 'not run',pc('ehp'),pc('hit'),len(p['take']),len(p['refund']),len(p['locked']),'picture' if pic else 'no picture'))
