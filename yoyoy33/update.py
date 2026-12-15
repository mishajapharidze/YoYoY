import secrets, hashlib
import json, re, time, os, sys, itertools, fcntl
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request,urlopen
ROOT=Path(__file__).resolve().parent
WEB=ROOT.parent/'public_html'/'yoyoy'
def stamp(t):
    return datetime.fromtimestamp(t,timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def sec(s):
    return int(datetime.fromisoformat(s.replace('Z','+00:00')).timestamp())
def request(url,body=None):
    headers={'User-Agent':'YoYoY/4.1','Accept':'application/json'}
    prefix='https://api.geckoterminal.com/api/v2/'
    demo_key=os.environ.get('COINGECKO_DEMO_KEY','').strip()
    if demo_key and url.startswith(prefix):
        url='https://api.coingecko.com/api/v3/onchain/'+url[len(prefix):]
        headers['x-cg-demo-api-key']=demo_key
    if body: headers['Content-Type']='application/json'
    with urlopen(Request(url,json.dumps(body).encode() if body else None,headers),timeout=18) as resp:
        return json.load(resp)
from urllib.error import HTTPError
from email.utils import parsedate_to_datetime
def cooldown(error):
    value=(error.headers or {}).get('Retry-After','').strip()
    if value.isdecimal():
        return max(13,int(value))
    if value:
        try:return max(13,int(parsedate_to_datetime(value).timestamp()-time.time())+1)
        except (TypeError,ValueError,OverflowError):pass
    return 65

def collect(base, optional=False):
    retried=False
    stopped=False
    out=[]
    for p in base:
        if stopped:
            out.append(dict(p,rows=[]))
            continue
        if out:time.sleep(13)
        url='https://api.geckoterminal.com/api/v2/networks/solana/pools/'+p['address']+'/trades'
        rows=[]
        try:
            try:
                payload=request(url)
            except HTTPError as e:
                if optional or e.code!=429:raise
                delay=cooldown(e)
                if retried or delay>90:
                    stopped=True
                    raise
                retried=True
                print('Pool',len(out)+1,'HTTP 429, retry in',delay,'s',flush=True)
                time.sleep(delay)
                payload=request(url)
            for item in payload['data'][:300]:
                a=item['attributes']
                h,u=a['tx_hash'],a['tx_from_address']
                if not all(re.fullmatch('[1-9A-HJ-NP-Za-km-z]{30,100}',x) for x in (h,u)):
                    raise ValueError('Invalid ID')
                try:
                    volume=float(a.get('volume_in_usd'))
                    if not 0<=volume<1e30:volume=None
                except (TypeError,ValueError,OverflowError):volume=None
                side=a.get('kind')
                rows.append([stamp(sec(a['block_timestamp'])),h,u,side if side in ('buy','sell') else None,volume])
            if not rows or max(sec(r[0]) for r in rows)>time.time()+60:
                raise ValueError('Invalid pool')
        except Exception as e:
            if getattr(e,'code',None)==429:stopped=True
            print('Unavailable pool',len(out)+1,type(e).__name__,getattr(e,'code',''))
            rows=[]
        out.append(dict(p,limited=stopped,rows=sorted(rows,key=lambda r:r[0],reverse=True)))

    return out

def valid(x):
    return isinstance(x,str) and bool(re.fullmatch('[1-9A-HJ-NP-Za-km-z]{32,44}',x))

def roster(base,prev):
    ids=prev.get('ids',[])
    if (6<=len(ids)<=12 and all(map(valid,ids)) and len(set(ids))==len(ids)
            and ids[3:6]==[p['address'] for p in base[3:6]]):
        return [dict(address=a) for a in ids]+[p for p in base if p['address'] not in ids]
    return base

def seed_references(catalog,prev):
    # Fill the six new reference slots once. Preserve their identities on subsequent runs.
    if len(prev.get('ids',[]))>=12:return catalog
    try:
        feed=request('https://api.geckoterminal.com/api/v2/networks/solana/pools')
        extras=list(candidates(feed,catalog[:6]))[:6]
        return catalog[:6]+[dict(address=a) for a in extras]+[p for p in catalog[6:] if p['address'] not in extras]
    except Exception as exc:
        print('Reference fallback',type(exc).__name__)
        return catalog
    finally:
        time.sleep(13)

def candidates(feed,data):
    used={p['address'] for p in data}
    ranked=[]
    for item in feed['data']:
        try:
            a=item['attributes']
            addr=a['address']
            mint=item['relationships']['base_token']['data']['id'].split('_')[-1]
            if not valid(addr) or not valid(mint) or mint=='So11111111111111111111111111111111111111112':continue
            m=a['transactions']['m5']
            count=int(m['buys'])+int(m['sells'])
            depth=float(a['reserve_in_usd'])
            if 12<=count<=350 and depth>=10000 and float(a['volume_usd']['m5'])>0:
                ranked.append((abs(count-100),-depth,addr,mint))
        except (KeyError,IndexError,AttributeError,ValueError,TypeError,OverflowError):continue
    seen={m for _,_,a,m in ranked if a in used}
    for _,_,a,m in sorted(ranked):
        if a not in used and m not in seen:
            seen.add(m)
            used.add(a)
            yield a

def rotate(data,end,now,prev):
    # Only replace stale pools or repeated gaps. Never rank by overlap.
    gaps=prev.get('gaps',[])
    slots=[i for i,p in enumerate(data[:3]) if
           (p['rows'] and sec(p['rows'][0][0])<now-900) or
           (not p['rows'] and p['address'] in gaps)]
    if not slots or any(p.get('limited') for p in data):return
    source='new_pools' if slots==[2] and now//3600%2 else 'pools'
    try:
        time.sleep(13)
        feed=request('https://api.geckoterminal.com/api/v2/networks/solana/'+source)
        for i,addr in zip(slots[:2],candidates(feed,data)):
            time.sleep(13)
            test=collect([dict(address=addr)],optional=True)[0]
            r=test['rows']
            if test.get('limited'):break
            if r and sec(r[0][0])>=end and sec(r[-1][0])<end-120 and any(end-120<=sec(x[0])<end for x in r):
                data[i]=test
                print('Replaced pool',i+1)
    except Exception as exc:
        print('Discovery skipped',type(exc).__name__)

def public(data):
    key=secrets.token_bytes(32)
    def token(x):
        return hashlib.blake2s(x.encode(),key=key,digest_size=16).hexdigest()
    return [dict(name='Pool '+str(i+1),key=hashlib.sha256(p['address'].encode()).hexdigest()[:20],dex='Masked',address='',
                 rows=[[t,token(h),token(a),*extra] for t,h,a,*extra in p['rows']])
            for i,p in enumerate(data)]

def metrics(rows,end,w):
    start=end-w
    sets=[{h for t,h in r if start<=t<end} for r in rows]
    cov=[bool(r and r[0][0]>=end and r[-1][0]<start) for r in rows]
    flags=[]
    for i,j in itertools.combinations(range(len(rows)),2):
        if sets[i]&sets[j]: flags.append(1)
        elif cov[i] and cov[j]: flags.append(0)
        elif not (cov[i] or cov[j]): flags.append(None)
        else:
            anchor,other=(i,j) if cov[i] else (j,i)
            r=rows[other]
            excluded=all(r and r[-1][0]<t<r[0][0] for t,h in rows[anchor] if start<=t<end)
            flags.append(0 if excluded else None)
    return flags,sum(cov)

def digest(data,end,now,history):
    rows=[[(sec(t),h) for t,h,a,*extra in p['rows']] for p in data]
    ages=sorted([end-r[-1][0]-1 for r in rows if r and r[0][0]>=end and end-r[-1][0]>1],reverse=True)
    w=min(3600,ages[min(4,len(ages)-1)] if ages else 120)
    ref,c=metrics(rows,end,120)
    auto,b=metrics(rows,end,w)
    hour=now//3600
    ids=[p['address'] for p in data]
    old=history.get(str(hour-1),{})
    delta='2m links · Δ 1h —'
    if len(old.get('ids',[]))==len(ids) and abs(end-old['end']-3600)<=600:
        def keys(items):
            return map(frozenset,itertools.combinations(items,2))
        prior=dict(zip(keys(old['ids']),old['flags']))
        pairs=[(prior[k],y) for k,y in zip(keys(ids),ref) if prior.get(k) is not None and y is not None]
        if pairs:
            plus=pairs.count((0,1))
            minus=pairs.count((1,0))
            delta=f'2m links · Δ 1h +{plus} / −{minus} · {len(pairs)}/{len(ref)} compared'
    if len(old.get('ids',[]))==len(ids):
        changed=', '.join('ABCDEFGHIJKL'[i] for i,x in enumerate(ids) if x!=old['ids'][i])
        if changed:delta+=' · Rotated '+changed
    hist={k:v for k,v in history.items() if k==str(hour-1)}
    gaps=[p['address'] for p in data if not p['rows']]
    current=history.get(str(hour),{})
    hist[str(hour)]=current if len(current.get('ids',[]))==len(ids) else dict(ids=ids,end=end,flags=ref,gaps=gaps)
    when=datetime.fromtimestamp(end,timezone.utc).strftime('%d %b · %H:%M UTC')
    def line(label,flags,covered):
        return f'{label} · {flags.count(1)}/{len(ref)} linked · {flags.count(None)} unknown · {covered}/{len(data)} pools covered'
    # Describe a verified group using only fully bracketed windows.
    note=[]
    for ids3 in itertools.combinations(range(6),3):
        sets=[{h for t,h in rows[i] if end-120<=t<end} for i in ids3]
        if all(rows[i] and rows[i][0][0]>=end and rows[i][-1][0]<end-120 for i in ids3) and all(x&y for x,y in itertools.combinations(sets,2)) and not set.intersection(*sets):
            note=['2m · '+'–'.join('ABCDEFGHIJKL'[i] for i in ids3)+' · All pairs linked · 0 shared by all three']
            break
    message='\n'.join([f'YoYoY · Solana · {when}',line('2m',ref,c),delta]+note
                       +([line(f'Auto {w}s',auto,b)] if w!=120 else [])
                       +([f'Unavailable pools · {len(gaps)}'] if gaps else [])
                       +['GeckoTerminal by CoinGecko · https://yoyoy.beta.ge/'])
    return message,delta,hist

def atomic(path,text,mode):
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf8",dir=path.parent,delete=False) as out:
        tmp=Path(out.name)
        out.write(text)
    try:
        tmp.chmod(mode)
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)

def webroot(base):
    public=base/'public_html'
    candidate=public/'yoyoy'
    for path in [public,candidate]:
        try:
            resolved=path.resolve(strict=True)
            if not resolved.is_dir():raise ValueError('Not a directory: '+str(path))
        except (OSError,RuntimeError) as e:
            raise ValueError(type(e).__name__+' at '+str(path)) from None
    parent=public.resolve(strict=True)
    if resolved.parent!=parent or resolved.name!='yoyoy':
        raise ValueError('Unexpected yoyoy link to '+str(resolved))
    if resolved.stat().st_uid!=os.geteuid():
        raise ValueError('Check ownership: '+str(resolved))
    for name in ['index.html','demo.html']:
        if (resolved/name).is_symlink():raise ValueError('Page is a symlink: '+name)
    return resolved

def main():
    global WEB
    lock=(ROOT/'update.lock').open('w')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    check='--publish' not in sys.argv
    print('Mode:', 'CHECK ONLY' if check else 'PUBLISH')
    WEB=webroot(ROOT.parent)
    import tempfile
    with tempfile.NamedTemporaryFile(dir=WEB) as test:
        test.write(b'write test')
    print('Web directory writable:',WEB)
    config=ROOT/'config.json'
    if config.exists():config.chmod(0o600)
    cfg=json.loads(config.read_text()) if config.exists() else dict(channel='',token='')
    if bool(cfg['channel'])!=bool(cfg['token']):raise ValueError('Incomplete Telegram configuration')
    demo=(ROOT/'demo.html').read_text(encoding='utf8')
    raw=demo.split('id="raw" type="application/json">')[1].split('</script>')[0]
    history=ROOT/'history.json'
    past=json.loads(history.read_text()) if history.exists() else {}
    prev=past[max(past,key=int)] if past else {}
    catalog=roster(json.loads(raw),prev)
    if not check:catalog=seed_references(catalog,prev)
    cap=max(12,min(48,int(cfg.get('pool_limit',12))))
    data=collect(catalog[:12])
    now=int(time.time())
    newest=sorted([sec(p['rows'][0][0]) for p in data if p['rows']],reverse=True)
    if len(newest)<2 or newest[0]>now+60 or newest[1]<now-600: raise ValueError('Stale sample')
    fresh=[v for v in newest if v>=now-190]
    end=min(now,fresh[-1] if len(fresh)>=2 else newest[1])
    if str(now//3600) not in past and not check:
        rotate(data,end,now,prev)
    if cap>12 and not any(p.get('limited') for p in data):
        extras=[p for p in catalog[12:] if p['address'] not in {r['address'] for r in data}]
        time.sleep(13)
        data.extend(collect(extras[:cap-12]))
    print('Pool rows:',[len(p['rows']) for p in data])
    msg,delta,hist=digest(data[:12],end,now,past)
    used={p['address'] for p in data}
    bank=(data+[dict(p,rows=[]) for p in json.loads(raw) if p['address'] not in used])[:48]
    missing=sum(not p['rows'] for p in data[:12])
    if missing:delta+=f" · {missing} pool{'s' if missing!=1 else ''} unavailable"

    channel=cfg['channel']
    link='<p>The free channel is not connected yet.</p>'
    if channel:
        if not re.fullmatch('@[a-zA-Z0-9_]{5,32}',channel): raise ValueError('Channel')
        link=f'<a class="btn pri" href="https://t.me/{channel[1:]}">Join the free channel ↗</a>'
    html=(ROOT/'template.txt').read_text(encoding='utf8').replace('DATA_HERE',json.dumps(public(bank),separators=(',',':')).replace('<',r'\u003c')).replace('END_HERE',stamp(end)).replace('MESSAGE_HERE',msg).replace('CHANNEL_HERE',link).replace('DELTA_HERE',delta)
    if check:
        print(msg)
        print('CHECK OK' if not missing else 'CHECK PARTIAL: missing pools',flush=True)
        if missing:sys.exit(2)
        return
    for name in ('demo.html','index.html'):
        target=WEB/name
        backup=ROOT/(name+'.original')
        if target.exists() and not backup.exists():
            with backup.open('xb') as f:f.write(target.read_bytes())
    atomic(WEB/'demo.html',demo,0o644)
    atomic(WEB/'index.html',html,0o644)
    atomic(history,json.dumps(hist),0o600)
    print('Published',stamp(end))
    state=ROOT/'sent.txt'
    key=str(now//3600)+channel
    if channel and cfg['token'] and (not state.exists() or state.read_text()!=key):
        response=request('https://api.telegram.org/bot'+cfg['token']+'/sendMessage',{'chat_id':channel,'text':msg,'disable_web_page_preview':True})
        if not response['ok']:raise RuntimeError('Telegram failed')
        atomic(state,key,0o600)
        print('Telegram OK')
if __name__=='__main__':
    try: main()
    except ValueError as e:
        sys.exit('FAIL: '+str(e)[:180])
    except Exception as e:
        sys.exit('Update failed: '+type(e).__name__+' '+str(getattr(e,'code','')))
