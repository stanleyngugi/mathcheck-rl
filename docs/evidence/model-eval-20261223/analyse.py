"""Re-scores each saved reply with plain Python, ignoring only the envelope (extra text, missing fence)."""
import json,re,collections,sys
def reply(t):
    for n in reversed(t['nodes']):
        m=n.get('message') or n
        if m.get('role')=='assistant':
            c=m.get('content'); return c if isinstance(c,str) else ''.join(p.get('text','') for p in c or [] if isinstance(p,dict))
    return ''
def ev(e,x,y=None): return eval(e,{'__builtins__':{}},{'x':x,'y':y})
def right(s,o):
    if s['kind']=='count_pairs':
        P=[[x,y] for x in range(s['x_start'],s['x_stop']) for y in range(s['y_start'],s['y_stop']) if ev(s['expression'],x,y)]
        return o.get('pairs')==P and o.get('answer')==len(P)
    V=[(x,ev(s['expression'],x)) for x in range(s['start'],s['stop'])]
    return o.get('answer')=={'count':lambda:sum(bool(v) for _,v in V),'sum':lambda:sum(v for _,v in V),'minimum':lambda:next(x for x,v in V if v)}[s['kind']]()
D=json.JSONDecoder()
def last_obj(r):
    out=None
    for m in re.finditer(r'\{\s*"',r):
        try: o,_=D.raw_decode(r[m.start():]); 
        except ValueError: continue
        if 'answer' in o: out=o
    return out
for tag in('q9','g26','q30'):
    T=[t for l in open(f'ev/{tag}/traces.jsonl',encoding='utf-8') for t in json.loads(l)['traces']]
    fam=collections.defaultdict(lambda:[0,0,0]); st=collections.Counter(); why=collections.Counter(); bad=0; cost=0
    for t in T:
        s=t['task']['data']['specification']; r=reply(t); o=last_obj(r); ok=t['info']['nv_status']=='checked_success'
        R=bool(o and right(s,o)); f=fam[s['kind']]; f[0]+=ok; f[1]+=R; f[2]+=1; st[t['info']['nv_status']]+=1
        if ok and not R or (t['info']['nv_status']=='mathematical_rejection' and R): bad+=1
        if R and not ok: why['no fence' if '```' not in r else 'extra text' if not re.fullmatch(r'\s*```.*```\s*',r,re.S) else t['info']['nv_reason']]+=1
        cost+=sum((c.get('usage') or {}).get('cost') or 0 for c in t['calls'])
    print(tag,t['agent']['config']['model'],'n',sum(f[2] for f in fam.values()),dict(st),'| rewarded',sum(f[0] for f in fam.values()),'| right ignoring format',sum(f[1] for f in fam.values()),'| right but unrewarded',dict(why),'| Lean/Python disagreements',bad,'| $%.4f'%cost)
    print('   ',{k:f'{a} rewarded, {b} right of {n}' for k,(a,b,n) in fam.items()},'errors',sum(bool(t['errors']) for t in T))
