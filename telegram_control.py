"""Read-only polling; acknowledge each update only after successful handling."""
import os, json, sys, time, re
from urllib.request import Request, urlopen
from dashboard import collect, handle
from registry import load_registry

def request(url, headers=None, payload=None):
    data=None if payload is None else json.dumps(payload).encode()
    with urlopen(Request(url, data=data, headers=headers or {}), timeout=20) as r:
        return json.load(r), r.headers

def poll(api, chat, records, registry, issue_url, now):
    offset=None
    for _ in range(20):
        args={'limit':1,'timeout':0,'allowed_updates':['message']}
        if offset is not None: args['offset']=offset
        result=api('getUpdates',args)
        if not result.get('ok'): raise RuntimeError('poll failed')
        if not result['result']: return
        update=result['result'][0]
        msg=update.get('message',{})
        reply=handle(update,chat,records,registry,issue_url) if isinstance(msg.get('text'),str) and 0 <= now-msg.get('date',0) <= 86400 else None
        if reply:
            sent=api('sendMessage',{'chat_id':chat,'text':reply,'link_preview_options':{'is_disabled':True}})
            if not sent.get('ok'): raise RuntimeError('send failed')
        offset=update['update_id']+1
        # Explicitly acknowledge on next request; a crash may duplicate a reply.

def main():
    registry=load_registry(os.environ['TEAM_REGISTRY'])
    target=os.environ['SPORTS_REPOSITORY']; issue=os.environ['SPORTS_ISSUE']
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',target) or not issue.isdigit(): raise ValueError('target')
    url=f'https://api.github.com/repos/{target}/issues/{issue}/comments?per_page=100'
    headers={'Authorization':'Bearer '+os.environ['SPORTS_TOKEN'],'Accept':'application/vnd.github+json'}
    comments=[]
    while url:
        if not url.startswith('https://api.github.com/'): raise ValueError('pagination')
        rows,h=request(url,headers); comments.extend(rows)
        url=next((m.group(1) for m in re.finditer(r'<([^>]+)>; rel="next"',h.get('Link',''))),None)
    def api(method,args):
        return request('https://api.telegram.org/bot'+os.environ['BOT_TOKEN']+'/'+method,{'Content-Type':'application/json'},args)[0]
    poll(api,os.environ['CHAT_ID'],collect(comments,registry),registry,f'https://github.com/{target}/issues/{issue}',int(time.time()))
if __name__=='__main__':
    try: main()
    except Exception: sys.exit('Dashboard polling failed; check configuration and service availability.')
