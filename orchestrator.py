"""Generic, read-only receipt triage. Never grants authorization."""
import re
from advisory import explicit_blocker
TEAMS = tuple('ABCDEFGHIJKLMN')
def fields(body, key):
    return re.findall(r'^'+re.escape(key)+r'\s*=\s*([^\r\n]+)', body, re.M)
def one(body,key):
    values=fields(body,key)
    return values[0].strip() if len(values)==1 else ''
def classify(body, registry):
    task=one(body,'TASK_ID'); team=task[:1]
    if team not in registry or task != registry[team]['task']: return None
    if fields(body,'TEAM') and one(body,'TEAM') != team: return None
    auths=fields(body,'AUTHORIZATION')+fields(body,'ARCHITECT_AUTHORIZATION')
    auth=auths[0].strip() if len(auths)==1 else ''
    if auth != registry[team]['authorization']: return None
    status=one(body,'STATUS')
    if not status: return None
    hashes=re.findall(r'(?<![a-fA-F0-9])[a-fA-F0-9]{64}(?![a-fA-F0-9])',body)
    artifacts=re.findall(r'\blibfile_[a-f0-9]+\b',body)
    blocked=explicit_blocker(body) or bool(re.search(r'BLOCK|PARTIAL|OPEN_BINDINGS|NOT_FINAL|FAIL|HOLD',status))
    ready='READY' in status or 'COMPLETE' in status
    state='BLOCKED_REVIEW' if blocked else 'REVIEW_REQUIRED' if ready and hashes and artifacts else 'RECEIPT_ONLY'
    return dict(team=team,task=task,state=state,hash_format_present=bool(hashes),artifact_reference_present=bool(artifacts),verified=False)
def queue(records, registry):
    return {t: {'state': records.get(t,{}).get('state','AWAITING_RECEIPT'), 'dependencies': {d:records.get(d,{}).get('state','AWAITING_RECEIPT') for d in registry[t].get('dependencies',[])}} for t in registry}
def prompt(record, receipt_url):
    return ('REVIEW ONLY: '+record['task']+'\nReceipt: '+receipt_url+'\nVerify artifact bytes, checksums, ownership, dependency and test evidence. Report blockers and proposed next task. No implementation, runtime, merge or deploy authorization granted.')
