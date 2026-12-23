import json,re,os
s=open('/home/claude/mocktest/data.js').read(); D=json.loads(s[s.index('=')+1:].strip().rstrip(';'))
key={q[4]:q[3] for q in D['q']}
M=json.load(open('match.json')); agree=dis=none=0; ex=[]
def letter(e):
    g=re.findall(r'correct (?:option|answer|choice) is\s*(?:option\s*)?\(?\s*([A-D])\b',e,re.I) or re.findall(r'[Oo]ption\s*\(?([A-D])\)?\s*is correct',e)
    return g[-1].upper() if g else None
for b,m in M.items():
    R={json.loads(l)['url']:json.loads(l) for l in open(f'raw/{b}.jsonl')} if os.path.exists(f'raw/{b}.jsonl') else {}
    for n,(url,how) in m.items():
        g=letter((R.get(url) or {}).get('exp') or '')
        if not g: none+=1
        elif g==key[f'{b}_{n}.jpg']: agree+=1
        else: dis+=1; ex.append((b,n))
print("agree",agree,"disagree",dis,f"({100*dis/(agree+dis):.1f}%)","no letter",none)
json.dump(ex,open('disagree.json','w'))
