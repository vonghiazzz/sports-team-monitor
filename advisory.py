"""Generic advisory rules; no authorization or external writes."""
import re
LABELS={'REVIEW_REQUIRED':'Cho nghiem thu','BLOCKED_REVIEW':'Vuong dieu kien','AWAITING_RECEIPT':'Cho bao cao','RECEIPT_ONLY':'Bao cao chua du'}
LABELS.update(REVIEW_REQUIRED='Chờ nghiệm thu',BLOCKED_REVIEW='Vướng điều kiện',AWAITING_RECEIPT='Chờ báo cáo',RECEIPT_ONLY='Báo cáo chưa đủ')
def explicit_blocker(body):
    for m in re.finditer(r'^\s*(BLOCKERS?(?:_[A-Z0-9_]+)?|DOWNSTREAM_CONSUMER)\s*[:=]\s*([^\r\n]+)',body,re.M):
        value=m[2].strip().upper()
        if value not in {'NONE','NO','N/A','0','RESOLVED','PASS'}: return True
    return False

def advisory(record, registry, url):
    team=record['team']; deps=registry[team].get('dependencies',[])
    return ('ĐỀ XUẤT — CHỈ REVIEW\nTeam '+team+' → Architect'+('\nPhối hợp kiểm tra: '+', '.join(deps) if deps else '')+'\n'+record['task']+'\n'+url+'\nKiểm tra artifact, SHA256, ownership, dependency và test. Xác định blocker và đề xuất bàn giao. Không cấp quyền sửa source, runtime, merge hoặc deploy.')
