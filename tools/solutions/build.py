import json,glob,os,re
def norm(t): t=re.sub(r'\\[a-zA-Z]+',' ',t or ''); return ' '.join(re.findall(r'[a-z]{3,}',t.lower()))[:220]
def letter(e):
    g=re.findall(r'correct (?:option|answer|choice) is\s*(?:option\s*)?\(?\s*([A-D])\b',e,re.I) or re.findall(r'[Oo]ption\s*\(?([A-D])\)?\s*is correct',e)
    return g[-1].upper() if g else None
_s=open('/home/claude/mocktest/data.js').read(); _D=json.loads(_s[_s.index('=')+1:].strip().rstrip(';')); KEY={q[4]:q[3] for q in _D['q']}
drop={'disagree':0,'unverifiable':0}
M=json.load(open('match.json')); os.makedirs('/home/claude/mocktest/sol',exist_ok=True); tot=0; miss=0
def clean(h):
    h=re.sub(r'<script.*?</script>','',h,flags=re.S|re.I); h=re.sub(r'\son\w+="[^"]*"','',h)
    h=re.sub(r'\s(data-orsrc|loading|style)="[^"]*"','',h)
    h=re.sub(r'<span class="tex">(.*?)</span>',r'\1',h,flags=re.S)
    h=re.sub(r'<p>\s*Hence,? the correct (option|answer) is[^<]*</p>\s*$','',h.strip(),flags=re.I)   # app shows the key itself
    return h.strip()
for b,m in M.items():
    f=f'raw/{b}.jsonl'
    if not os.path.exists(f): continue
    R={json.loads(l)['url']:json.loads(l) for l in open(f)}
    out={}; T=json.load(open(f'/home/claude/types/text_{b}.json'))
    for n,(url,how) in m.items():
        x=R.get(url)
        img=f'{b}_{n}.jpg'
        if not (x and x.get('exp')): miss+=1; continue
        g=letter(x['exp']); words=len(norm(T.get(img,'')).split())
        if g and g!=KEY[img]: drop['disagree']+=1; continue
        if not g and words<6: drop['unverifiable']+=1; continue
        out[img]=clean(x['exp'])
    json.dump(out,open(f'/home/claude/mocktest/sol/{b}.json','w'),ensure_ascii=False,separators=(',',':')); tot+=len(out)
print("solutions written:",tot,"dropped:",drop,"| matched but not downloaded yet:",miss)
