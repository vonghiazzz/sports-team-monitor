import json

def load_registry(raw):
    data=json.loads(raw)
    if set(data)!=set('ABCDEFGHIJKLMN'): raise ValueError('Invalid registry teams')
    for t,r in data.items():
        if not isinstance(r,dict) or not isinstance(r.get('task'),str) or not r['task'].startswith(t+'-') or not str(r.get('authorization','')).isdigit(): raise ValueError('Invalid task binding')
        if any(d not in data or d==t for d in r.get('dependencies',[])): raise ValueError('Invalid dependency')
        r['authorization']=str(r['authorization'])
    return data
