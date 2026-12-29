"""python test_optimize.py : click order and overlay wording, no calculator needed."""
from optimize import order
n=lambda i,l:{'id':i,'name':str(i),'links':l,'val':i}
# start 0 - 1 - 2 - 3, new route 0 - 9 - 3 replaces 1 and 2; 4 and 5 hang off 3 and 4
o=[n(1,[0,2]),n(2,[1,3]),n(3,[2,9,4]),n(4,[3,5]),n(5,[4]),n(6,[0])]
p=lambda pts:dict(starts=[0],points=pts,orig=o,take=[n(9,[0,3])],refund=[o[1]],final=[{'id':i,'mode':0} for i in(1,3,4,5,6,9)])
s=order(p(1)); assert [(a,x['id']) for a,x in s]==[('take',9),('refund',2)],s
s=order(p(0)); assert [a for a,_ in s]==['refund','take','refund','take'] and s[0][1]['id']==s[3][1]['id']!=3,s
# 3 needs both 1 and 2, so 1 cannot be refunded even though 3 still touches 2
o=[n(1,[0,3]),n(2,[0,3]),{**n(3,[1,2]),'needs':[1,2]}]
try: order(dict(starts=[0],points=0,orig=o,take=[],refund=[o[0]],final=[{'id':2,'mode':0},{'id':3,'mode':0}])); raise SystemExit('should have refused')
except AssertionError: pass
from overlay import verdict
for v,w in(((5,2,2,''),'Better'),((-3,-1,-1,''),'Worse'),((0,.1,0,''),'No real change'),((5,-4,-6,''),'More damage, less defence'),((9,9,9,'short 5 Str'),"Can't wear it yet")): assert verdict(*v)[0]==w,(v,w)
from optimize import layout,tree,where
T=dict(nodes={'1':dict(isNotable=True,name='Big'),'2':{},'3':dict(isNotable=True,name='Mine')}); P={1:(0,0),2:(100,10),3:(100,300)}
assert where(2,{3},T,P)=='right of Big' and where(2,{1},T,P)=='right of Big, which you have' and where(9,{1},T,P)=='',where(2,{3},T,P)
T=tree(); P,E=layout(T); assert len(P)>3000 and len(E)>3000
print('ok')
