import re, json, sys
txt = open(sys.argv[1], encoding='utf-8').read().splitlines()
sec_re = re.compile(r'^\s*(\d{3}\.\d)\s+(\S.*?)\s*$')
grp_re = re.compile(r'^\s*(\d00)\s+([A-Z][A-Za-z ]+?)\s{2,}')
item_re = re.compile(r'^\s{2,8}(\d+|--)\s+([A-Z0-9][A-Z0-9-]*GT|[0-9]{4,}[A-Z0-9-]*|T\d+GT)\s+(.+?)\s*(?:\.\s?){3,}.*?(\d+|AR|-)?\s*$')
item2 = re.compile(r'^\s{2,8}(\d+|--)\s+(\S+GT|\d{4,}\S*)\s+(.+?)\s*$')
sec=None; grp=None; out=[]; last=None
start = next(i for i,l in enumerate(txt) if '001.1 Parts Stocking List' in l and 'Item' not in l and '. .' not in l)
for l in txt[start:]:
    if 'Part Number Index' in l and '. .' not in l and len(l.strip())<40: break
    m = sec_re.match(l)
    if m and '. .' not in l and len(m.group(2))<90:
        sec=(m.group(1), m.group(2).strip()); continue
    g = grp_re.match(l)
    if g: grp=(g.group(1), g.group(2).strip())
    m = item_re.match(l) or item2.match(l)
    if m and sec:
        desc = re.sub(r'(\s?\.){3,}.*$','',m.group(3)).strip()
        q = re.search(r'(?:\.\s?){3,}\s*(\S+)\s*$', l)
        last = dict(group=grp[0] if grp else sec[0][0]+'00', section=sec[0], section_name=sec[1], item=m.group(1), pn=m.group(2), desc=desc, qty=q.group(1) if q else '')
        out.append(last); continue
    s=l.strip()
    if last and s and l.startswith(' '*15) and not re.search(r'GS-\d|Part No\.|January|Item', s) and len(s)<80 and last['section']==(sec[0] if sec else None):
        last['note']=(last.get('note','')+' '+s).strip()
json.dump(out, open(sys.argv[2],'w'), ensure_ascii=False, indent=0)
print(len(out))
