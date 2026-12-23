import json,re,glob,os,difflib
s=open('/home/claude/mocktest/data.js').read(); D=json.loads(s[s.index('=')+1:].strip().rstrip(';'))
C=json.loads(open('/home/claude/mocktest/classes.js').read().split('=',1)[1].rstrip(';'))
def norm(t): t=re.sub(r'\\[a-zA-Z]+',' ',t or ''); return ' '.join(re.findall(r'[a-z]{3,}',t.lower()))[:220]
ours={}
for q in D['q']:
    b,n=q[4].rsplit('_',1); ours.setdefault(b,{})[int(n[:-4])]=q[2]
res={}; stats=[0,0,0,0]
for b,O in sorted(ours.items()):
    if C.get(b,0)==-1 or not os.path.exists(f'lists/{b}.json'): continue
    L=json.load(open(f'lists/{b}.json')); site={x['i']:x for x in L}
    tf=f'/home/claude/types/text_{b}.json'; T={int(k.rsplit('_',1)[1][:-4]):v for k,v in json.load(open(tf)).items()} if os.path.exists(tf) else {}
    used=set(); m={}
    pairs=[]
    for n,tag in O.items():
        if not T.get(n): continue
        a=norm(T[n])
        for x in L:
            if x['tag']!=tag: continue
            r=difflib.SequenceMatcher(None,a,norm(x['stem'])).ratio()
            if x['i']==n: r+=0.08          # small nudge towards the same number
            pairs.append((r,n,x['url']))
    pairs.sort(reverse=True)
    for r,n,u in pairs:
        if r<0.5 or n in m or u in used: continue
        m[n]=(u,'num' if any(x['i']==n and x['url']==u for x in L) else 'text'); used.add(u)
    res[b]=m
    stats[0]+=len(O); stats[1]+=sum(1 for v in m.values() if v[1]=='num'); stats[2]+=sum(1 for v in m.values() if v[1]=='text')
print("current-syllabus questions:",stats[0],"| matched by number:",stats[1],"| by text:",stats[2],"| unmatched:",stats[0]-stats[1]-stats[2])
json.dump(res,open('match.json','w'))
