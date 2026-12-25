from integration import enrich
import os,json,urllib.request,urllib.parse,re,sys
from pathlib import Path

def request(url,headers=None,data=None):
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers or {},data=data),timeout=30) as r:
        return json.load(r),r.headers

def run():
    token=os.environ['SPORTS_TOKEN']; target=os.environ['SPORTS_REPOSITORY']; issue=os.environ['SPORTS_ISSUE']; bot=os.environ['BOT_TOKEN']; chat=os.environ['CHAT_ID']
    headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'}
    state=Path('cursor.txt'); cursor=int(state.read_text().strip())
    url=f'https://api.github.com/repos/{target}/issues/{issue}/comments?per_page=100'; comments=[]
    while url:
        rows,h=request(url,headers); comments.extend(rows)
        url=next((m.group(1) for m in re.finditer(r'<([^>]+)>; rel="next"',h.get('Link',''))),None)
    for c in sorted(comments,key=lambda c:c['id']):
        if c['id']<=cursor: continue
        body=c.get('body') or ''
        team=re.search(r'(?mi)^\s*TEAM\s*=\s*([A-N])\b',body) or re.search(r'(?mi)^\s*TASK_ID\s*=\s*([A-N])-',body)
        status=re.search(r'(?mi)^\s*(?:STATUS|VERDICT|CHECKPOINT)\s*=\s*([^\r\n]{1,150})',body)
        label='Team '+team.group(1).upper() if team else 'Control issue'
        message=f'Sports monitor: {label}\n'+(status.group(1) if status else 'New receipt / comment')+'\n'+c['html_url']
        message=enrich(body, os.environ.get('TEAM_REGISTRY',''), c['html_url'], message)
        result,_=request('https://api.telegram.org/bot'+bot+'/sendMessage',{'Content-Type':'application/json'},json.dumps({'chat_id':chat,'text':message,'link_preview_options':{'is_disabled':True}}).encode())
        if not result.get('ok'): raise RuntimeError()
        # Persist only a numeric cursor; no private text in public repository.
        state.write_text(str(c['id'])+'\n')
if __name__=='__main__':
    try: run()
    except Exception: sys.exit('Monitor request failed; check credentials and service availability.')
