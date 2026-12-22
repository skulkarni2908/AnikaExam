import json,sys
L=json.load(open(sys.argv[1])); s=open('/home/claude/mocktest/data.js').read(); D=json.loads(s[s.index('=')+1:].strip().rstrip(';'))
ch=L['chapter']; a,b=L['range']
ns=sorted(int(q[4].rsplit('_',1)[1][:-4]) for q in D['q'] if q[4].rsplit('_',1)[0]==ch and a<=int(q[4].rsplit('_',1)[1][:-4])<=b)
got={int(k) for k in L['q']}; err=[]
miss=[n for n in ns if n not in got]; extra=[n for n in got if n not in ns]
if miss: err.append(f"missing labels for {miss[:30]}")
if extra: err.append(f"labels for numbers not in this chapter/range: {extra[:30]}")
bad=[k for k,v in L['q'].items() if v not in L['types']]
if bad: err.append(f"codes not defined in types: {bad[:20]}")
seen={}
for name,m in L.get('fam',[]):
    if len(m)<2 and "__part" not in sys.argv[1]: err.append(f"family with <2 members: {name}")
    for n in m:
        if n in seen: err.append(f"#{n} in two families: {seen[n]!r} and {name!r}")
        seen[n]=name
        if n not in got: err.append(f"family member #{n} not labelled")
print("OK" if not err else "PROBLEMS:\n"+"\n".join(err)); print(f"{len(got)} labelled of {len(ns)} in range; {len(L['types'])} types; {len(L.get('fam',[]))} families")
