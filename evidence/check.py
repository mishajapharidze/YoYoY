"""YoYoY offline evidence screen. Python 3.9+, standard library only."""
from collections import Counter,defaultdict
from datetime import datetime
import json,zipfile,math
from pathlib import Path
root=Path(__file__).resolve().parent
def ceil(a,b):return (a+b-1)//b if b else 0
def bounds(b,s,x,y,u):
    d=x+y-u;n=b+s
    if not (n and all(type(z)==int and z>=0 for z in (b,s,x,y,u)) and 0<=d<=min(x,y) and x<=b and y<=s and bool(b)==bool(x) and bool(s)==bool(y)):return None
    return max(ceil(n,u),ceil(b+d,x),ceil(s+d,y),2 if d else 1),n-x-y+2 if d else max(b-x+1,s-y+1)
def decide(a,pct):
    limits=bounds(*a)
    if not limits:return 'unknown'
    lo,hi=limits;k=ceil((a[0]+a[1])*pct,100)
    return 'yes' if lo>=k else 'no' if hi<k else 'detail'
def exhaustive():
    m=defaultdict(set)
    def walk(b,s,x,y,u,top):
        if u:m[b,s,x,y,u].add(top)
        for t in range(1,10-b-s):
            for i in range(t+1):walk(b+i,s+t-i,x+(i>0),y+(i<t),u+1,max(top,t))
    walk(0,0,0,0,0,0)
    for k,v in m.items():assert bounds(*k)==(min(v),max(v)),(k,v,bounds(*k))
    print('Exact extrema through 9 trades:',len(m),'summary tuples')
def pilot():
    stats=Counter()
    with zipfile.ZipFile(root/'Solana-HMF-pilot.zip') as z:
        for i in [0,1,2,9,10,15]:
            rows=[a['attributes'] for a in json.loads(z.read('tr'+str(i)))['data']]
            data=[(int(datetime.fromisoformat(a['block_timestamp'].replace('Z','+00:00')).timestamp()),a['kind'],a['tx_from_address']) for a in rows]
            for end in range(min(data)[0]+121,max(data)[0]+1,120):
                r=[(k,w) for t,k,w in data if end-120<=t<end]
                if not r:continue
                buy=[w for k,w in r if k=='buy'];sell=[w for k,w in r if k=='sell']
                counts=Counter(w for k,w in r);obs=max(counts.values())
                a=len(buy),len(sell),len(set(buy)),len(set(sell)),len(counts)
                l,h=bounds(*a);assert l<=obs<=h
                for pct in [20,33,50,75,90]:
                    v=decide(a,pct)
                    assert v=='detail' or (v=='yes')==(100*obs>=pct*len(r))
                    stats[pct,v]+=1
    print('Reconstructed nonempty 120s windows',stats)
def run():
    pools={}
    with zipfile.ZipFile(root/'Solana-screen.zip') as z:
        for i in range(1,6):
            for row in json.loads(z.read('new'+str(i)))['data']:
                a=row['attributes'];m=a['transactions']['m5']
                v=[m.get(k) for k in ['buys','sells','buyers','sellers','unique_traders']]
                assert bounds(*v)
                pools.setdefault(row['id'],dict(name=a['name'],address=a['address'],v=v,limits=bounds(*v)))
    data=list(pools.values())
    for size in [48,90]:
        for minimum in [1,10]:
            q=[a['v'] for a in data[:size] if sum(a['v'][:2])>=minimum]
            print(size,minimum,len(q),'both sides',sum(x+y>u for b,s,x,y,u in q),'dual wallets',sum(x+y-u for b,s,x,y,u in q))
            for pct in [50,75,90]:print(pct,Counter(decide(v,pct) for v in q))
    (root/'data.json').write_text(json.dumps(data),encoding='utf8')
if __name__=='__main__':exhaustive();pilot();run()
if __name__=='__main__':
    (root/'YoYoY-Lab.html').write_text((root/'view.txt').read_text(encoding='utf8').replace('DATA15',(root/'data.json').read_text().replace('<',r'\u003c')),encoding='utf8')
