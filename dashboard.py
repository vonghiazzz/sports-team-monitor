"""Read-only Vietnamese dashboard."""
from orchestrator import classify, queue
from advisory import LABELS, advisory

def collect(comments, registry):
    records={}
    for c in sorted(comments,key=lambda x:x['id']):
        r=classify(c.get('body') or '',registry)
        if r:
            r['id']=c['id']; records[r['team']]=r
    return records

def render(command, records, registry, issue_url):
    parts=command.strip().split()
    if not parts:return None
    cmd=parts[0]
    if cmd=='/help':return '/dashboard /progress /done /blocked /next /team A /pending /review /handoff /priority'
    if cmd=='/team' and len(parts)==2:
        t=parts[1].upper()
        if t not in registry:return 'Unknown team'
        r=records.get(t)
        return advisory(r,registry,issue_url+'#issuecomment-'+str(r['id'])) if r else 'Team '+t+': AWAITING_RECEIPT — Chờ báo cáo'
    if cmd not in ('/dashboard','/progress','/done','/blocked','/next','/pending','/review','/handoff','/priority'):return None
    states=queue(records,registry)
    lines=['SPORTS PM V3 | Trạng thái tự báo cáo']
    for t,v in states.items():
        s=v['state']
        if cmd=='/done' and s!='REVIEW_REQUIRED':continue
        if cmd=='/blocked' and s!='BLOCKED_REVIEW':continue
        if cmd in ('/next','/pending','/review','/handoff','/priority') and s not in ('REVIEW_REQUIRED','BLOCKED_REVIEW'):continue
        lines.append(f'{t}: {s} - {LABELS[s]}')
        if cmd in ('/next','/review','/handoff','/priority'):
            lines.append('  Architect review; no execution authorization')
            if v['dependencies']:lines.append('  Phối hợp: '+', '.join(v['dependencies']))
    return '\n'.join(lines+['No automatic approval or runtime admission.','Không tự cấp quyền thực thi.'])

def handle(update,allowed_chat,records,registry,issue_url):
    m=update.get('message',{}); chat=m.get('chat',{})
    if chat.get('type')!='private' or str(chat.get('id'))!=str(allowed_chat):return None
    return render(m.get('text',''),records,registry,issue_url)
