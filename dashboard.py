"""Read-only Telegram command rendering; no network or authorization writes."""
from orchestrator import classify, queue, prompt

def collect(comments, registry):
    records = {}
    for c in sorted(comments, key=lambda x: x['id']):
        r = classify(c.get('body') or '', registry)
        if r:
            r['id'] = c['id']
            records[r['team']] = r
    return records

def render(command, records, registry, issue_url):
    command = command.strip().split()
    if not command: return None
    cmd = command[0]
    if cmd == '/help': return '/dashboard /progress /done /blocked /next /team A /pending'
    if cmd == '/team' and len(command)==2:
        t=command[1].upper()
        if t not in registry: return 'Unknown team'
        r=records.get(t)
        return f'Team {t}: '+(prompt(r,issue_url+'#issuecomment-'+str(r['id'])) if r else 'AWAITING_RECEIPT')
    if cmd not in ('/dashboard','/progress','/done','/blocked','/next','/pending'): return None
    states=queue(records,registry)
    lines=['SPORTS PM | Reported status only']
    for t, v in states.items():
        s=v['state']
        if cmd=='/done' and s!='REVIEW_REQUIRED': continue
        if cmd=='/blocked' and s!='BLOCKED_REVIEW': continue
        if cmd in ('/next','/pending') and s not in ('REVIEW_REQUIRED','BLOCKED_REVIEW'): continue
        lines.append(f'{t}: {s}')
        if cmd=='/next': lines.append('  Architect review; no execution authorization')
    return '\n'.join(lines+['No automatic approval or runtime admission.'])

def handle(update, allowed_chat, records, registry, issue_url):
    m=update.get('message',{})
    chat=m.get('chat',{})
    if chat.get('type')!='private' or str(chat.get('id'))!=str(allowed_chat): return None
    return render(m.get('text',''),records,registry,issue_url)
