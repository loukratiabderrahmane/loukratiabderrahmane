"""Fetch actual GitHub contribution calendar. Fail without overwriting on error."""
import json, os, urllib.request
from pathlib import Path
from datetime import datetime, timezone, timedelta
root=Path(__file__).resolve().parents[1]
end=datetime.now(timezone.utc); start=end-timedelta(days=364)
query='''query($login:String!, $from:DateTime!, $to:DateTime!) { user(login:$login) { contributionsCollection(from:$from,to:$to) { contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }'''
req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':{'login':'loukratiabderrahmane','from':start.isoformat(),'to':end.isoformat()}}).encode(),headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'profile-cards'})
with urllib.request.urlopen(req,timeout=45) as resp: result=json.load(resp)
if result.get('errors'): raise RuntimeError(result['errors'])
weeks=result['data']['user']['contributionsCollection']['contributionCalendar']['weeks']; days=[d for w in weeks for d in w['contributionDays'] if start.date().isoformat()<=d['date']<=end.date().isoformat()]
if not days: raise RuntimeError('No calendar days returned')
(root/'data'/'contributions.json').write_text(json.dumps({'days':days},indent=2)+'\n',encoding='utf-8')
