import json,re,sys
pages={int(k):v for k,v in json.load(open(sys.argv[1])).items()}
secs=json.load(open(sys.argv[2]))
item_re=re.compile(r'^\s{2,8}([0-9]{1,3}-?|[A-Z]-|--)\s+(\S+)?\s{2,}(.+?)\s*$')
out=[];fig={}
for s,info in secs.items():
    fig[s]=info['pages']
    for fp in info['pages']:
        tp=fp+1; t=pages.get(tp,'')
        if not re.search(r'Item\s+Part No',t): continue
        last=None
        for l in t.splitlines():
            m=re.match(r'^\s{2,8}([0-9]{1,3}[A-Z]?-?|[A-Z]-|--)\s+(.*)$',l)
            if m and not l.strip().startswith('Item'):
                rest=m.group(2)
                pm=re.match(r'([A-Z0-9][A-Z0-9-]*GT|\d{3,}[A-Z0-9-]*)\s+(.*)$',rest)
                pn,desc=(pm.group(1),pm.group(2)) if pm else ('',rest)
                q=re.search(r'(?:\.\s?){2,}\s*\.*(\d+|AR)?\s*$',desc)
                qty=q.group(1) if q and q.group(1) else ''
                desc=re.sub(r'\s*(?:\.\s?){2,}.*$','',desc).strip()
                desc=re.sub(r'\s{3,}.*$','',desc) if not pm else desc
                if desc.startswith('Ref.'): pn=''
                last=dict(section=s,item=m.group(1).rstrip('-') if m.group(1)!='--' else '',sub=m.group(1).endswith('-'),pn=pn,desc=desc,qty=qty,fig=fp)
                out.append(last); continue
            st=l.strip()
            if last and st and re.match(r'^\s{15,30}\S',l) and not re.search(r'GS-1530|Part No\.|April 2025|Components\s*$',st) and len(st)<130:
                last['note']=(last.get('note','')+' '+st).strip()
SN=94179
def applies(o):
    n=(o.get('note','')+' '+o['desc'])
    for m in re.finditer(r'\b(to|from)\s+(?:SN\s+)?([^;)]*)',n):
        for g in re.finditer(r'GS46\w*-(\d+)',m.group(2).split(' from ')[0].split(' to ')[0]):
            v=int(g.group(1))
            if m.group(1)=='to' and SN>v: return False
            if m.group(1)=='from' and SN<v: return False
    models=re.findall(r'GS-\s?(\d{4})\b(?!-)',o.get('note',''))
    if models and '3246' not in models: return False
    if re.search(r'\bGS-?30\b|GS-?30[ABC]\b',o.get('note','')) and not re.search(r'GS-?46|3246',o.get('note','')): return False
    return True
for o in out: o['ok']=applies(o)
json.dump(out,open(sys.argv[3],'w'),ensure_ascii=False,indent=0)
print(len(out),len({o['pn'] for o in out if o['pn']}))
