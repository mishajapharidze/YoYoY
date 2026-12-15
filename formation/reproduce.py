import datetime as dt,json,itertools as it
p=json.loads(open('../yoyoy33/demo.html').read().split('id="raw" type="application/json">')[1].split('</script>')[0])
def sec(t):
 d=dt.datetime.fromisoformat(t.replace('Z','+00:00'))
 return d.minute*60+d.second
def time(s):return '08:%02d:%02d'%divmod(s,60)
P=[[(sec(t),h,v) for t,h,a,k,v in x['rows']] for x in p[3:6]]
a=max(min(t for t,h,v in x) for x in P)+1
b=min(max(t for t,h,v in x) for x in P)
print(time(a),time(b))
pairs=[(0,1),(0,2),(1,2)]
def calc(t,w):
 rows=[[(h,v) for s,h,v in x if t-w<=s<t] for x in P]
 H=[set(h for h,v in x) for x in rows]
 shared=[H[i]&H[j] for i,j in pairs]
 n=list(map(len,shared))
 trip=len(set.intersection(*H))
 V=[sum(v for h,v in x) for x in rows]
 N=list(map(len,H))
 U=set.union(*shared)
 frac=sum(v for x in rows for h,v in x if h in U)/sum(V)
 return [time(t),n,trip,N,V,frac,len(U)]
out={}
for w in [15,30,45,60,90,120]:
 data=out[w]=[calc(t,w) for t in range(a+w,b+1)]
 print("triple",sum(bool(x[2]) for x in data))
 runs=[(k,list(g)) for k,g in it.groupby(data,lambda x:min(x[1])>x[2])]
 print(w,len(data),sum(min(x[1])>x[2] for x in data),sum(min(x[1])-x[2]>=2 for x in data),[(g[0][0],g[-1][0],len(g)) for k,g in runs if k])
 if w==30:
  for k,g in runs:
   if k: print(g[0],g[-1])
import statistics as stats
Z=[dict((h,t) for t,h,v in x if a<=t<b) for x in P]
for w,data in out.items():
 for r in data:
  r[1]=[k-r[2] for k in r[1]]
  r.append(sum(all([v-(i==j)>0 for i,v in enumerate(r[1])]) * v for j,v in enumerate(r[1]))+r[2]*all(r[1]))
 print('same',w,sum(all(x[1]) for x in data[-145:]),'robust',sum(min(x[1])>=2 for x in data[-145:]))
assert b-a==264
assert all(len({x[h] for x in Z if h in x})==1 for h in set.union(*map(set,Z)))
events=[[Z[i][h]-a for h in (Z[i].keys()&Z[j].keys())-Z[3-i-j].keys()] for i,j in pairs]
print('pair-only counts',list(map(len,events)))
result={}
for anchor in range(3):
 scores={}
 for w,series in out.items():
  def mask(e,k):
   m=0
   for v in e:m|=((1<<w)-1)<<((v+k)%264)
   return (m>>119)&((1<<145)-1)
  A,B,C=[[mask(e,k) for k in range(264)] for e in events]
  hits=[(x&y&z).bit_count() for x in (A[:1] if anchor==0 else A) for y in (B[:1] if anchor==1 else B) for z in (C[:1] if anchor==2 else C)]
  assert hits[0]==sum(all(r[1]) for r in series[-145:])
  scores[w]=hits
  if not anchor:result[w]=[hits[0],stats.median(hits),sum(x>=hits[0] for x in hits),sum(min(r[1])>=2 for r in series[-145:])]
 from collections import Counter
 tails=[]
 for hits in scores.values():
  c=Counter(hits);rank={v:sum(c[k] for k in c if k>=v) for v in c}
  tails.append([rank[x] for x in hits])
 mins=list(map(min,zip(*tails)))
 print('anchor',anchor,'six counts',[x[0] for x in tails],'min-tail adjusted',sum(x<=mins[0] for x in mins),len(mins))
print(result)
json.dump([result,{w:s[-145:] for w,s in out.items()}],open('results.json','w'))
for w,series in out.items():
 for t,r in enumerate(series,a+w):
  sets=[{h for s,h,v in x if t-w<=s<t} for x in P]
  shared={h for h in set.union(*sets) if sum(h in x for x in sets)>1}
  def triangle(h):
   A,B,C=[x-{h} for x in sets]
   return bool((A&B)-C and (A&C)-B and (B&C)-A)
  assert sum(map(triangle,shared))==r[7]
print('Exclusions verified')
