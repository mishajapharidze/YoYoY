"""Offline checks. No keys, network or publishing."""
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parent/'yoyoy33'
sys.path.insert(0,str(root))
import update
html=(root/'demo.html').read_text(encoding='utf8')
pools=json.loads(html.split('id="raw" type="application/json">')[1].split('</script>')[0])[:6]
end=update.sec('2026-12-13T08:28:05Z')
msg,_,history=update.digest(pools,end,end,{})
assert '4/15 linked' in msg and '5 unknown' in msg
assert '0 shared by all three' in msg
assert update.digest(update.public(pools),end,end,{})[0]==msg
assert all(p['address'] not in json.dumps(update.public(pools)) for p in pools)
assert update.digest(pools,end+600,end+600,history)[2]==history
print('PASS · replay, coverage, masked links, hourly baseline')
