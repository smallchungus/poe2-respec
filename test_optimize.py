"""python test_optimize.py : click order logic, no calculator needed."""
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
print('ok')
