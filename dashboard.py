"""Read-only V4 advisory; never grants execution authority."""
from datetime import datetime, timezone
from collections import Counter
from orchestrator import classify, queue
from advisory import LABELS, advisory

PRIORITY = ('GIJ','ACEHKB','DFLMN')

def collect(comments, registry):
    records={}
    for c in sorted(comments,key=lambda x:x['id']):
        r=classify(c.get('body') or '',registry)
        if r:
            r.update(id=c['id'], created_at=c.get('created_at'))
            records[r['team']]=r
    return records

def render(command, records, registry, issue_url):
    parts=command.strip().split()
    if not parts:return None
    cmd=parts[0]
    states=queue(records,registry)
    def state(t):return states[t]['state']
    def line(t):return f'{t}: {state(t)} - {LABELS[state(t)]}'
    def url(t):return issue_url+'#issuecomment-'+str(records[t]['id'])
    def age(t):
        try:return max(0,(datetime.now(timezone.utc)-datetime.fromisoformat(records[t]['created_at'].replace('Z','+00:00'))).total_seconds()/3600)
        except (KeyError,TypeError,ValueError,AttributeError):return None
    if cmd=='/help':return '/dashboard /progress /done /blocked /next /team A /pending /review /handoff /priority /owner /stalled'
    if cmd=='/team' and len(parts)==2:
        t=parts[1].upper()
        if t not in registry:return 'Team không hợp lệ'
        return line(t)+'\n'+(advisory(records[t],registry,url(t)) if t in records else 'Chưa có báo cáo khớp nhiệm vụ.')
    lines=['SPORTS PM V4 | '+cmd]
    if cmd in ('/dashboard','/progress'):
        counts=Counter(state(t) for t in registry)
        lines.append(f'Đã nhận {len(records)}/{len(registry)} báo cáo; chưa xác minh độc lập.')
        lines.extend(f'{LABELS[s]}: {n}' for s,n in sorted(counts.items()))
        lines.extend(line(t) for t in sorted(registry))
    elif cmd=='/review':
        for t in sorted(records):
            r=records[t]
            lines.extend([line(t),f"  SHA256: {'có định dạng' if r['hash_format_present'] else 'thiếu'}; artifact: {'có tham chiếu' if r['artifact_reference_present'] else 'thiếu'}; byte chưa xác minh",url(t)])
    elif cmd=='/handoff':
        for t in sorted(registry):
            for d in states[t]['dependencies']:
                lines.append(f'{d} → {t}: {LABELS[state(d)]}; HOLD đến khi Architect xác nhận contract và bằng chứng.')
        if len(lines)==1:lines.append('Registry chưa khai báo dependency; không suy đoán bàn giao.')
    elif cmd=='/priority':
        for i,group in enumerate(PRIORITY):
            lines.append(f'P{i} — ưu tiên cấu hình, không phải phê duyệt')
            lines.extend(line(t) for t in group if t in registry)
    elif cmd=='/owner':
        lines.append('Các blocker cần Architect phân loại trước khi chuyển Owner; không suy ra yêu cầu phê duyệt.')
        lines.extend(line(t)+'\n'+url(t) for t in sorted(records) if state(t)=='BLOCKED_REVIEW')
    elif cmd=='/stalled':
        lines.append('Ngưỡng đề xuất: 24 giờ kể từ báo cáo gần nhất; không phải deadline.')
        for t in sorted(registry):
            a=age(t)
            if a is None:lines.append(t+': chưa đủ mốc thời gian')
            elif a>=24:lines.append(f'{t}: {a:.0f} giờ từ báo cáo gần nhất')
    elif cmd in ('/next','/pending','/done','/blocked'):
        for t in sorted(registry):
            s=state(t)
            if cmd=='/done' and s!='REVIEW_REQUIRED':continue
            if cmd=='/blocked' and s!='BLOCKED_REVIEW':continue
            if cmd=='/pending' and s=='REVIEW_REQUIRED':continue
            lines.append(line(t))
            if cmd=='/next':lines.append('  Architect review; no execution authorization' if t in records else '  Yêu cầu báo cáo đúng nhiệm vụ')
    else:return None
    return '\n'.join(lines+['Không tự cấp quyền thực thi.'])

def handle(update,allowed_chat,records,registry,issue_url):
    m=update.get('message',{}); chat=m.get('chat',{})
    if chat.get('type')!='private' or str(chat.get('id'))!=str(allowed_chat):return None
    return render(m.get('text',''),records,registry,issue_url)
