import json,glob,re,os
SOL='/home/claude/mocktest/sol'
W={}
for f in glob.glob('work/*.json'):
    if f.endswith('all.json'): continue
    for w in json.load(open(f)): W[w['img']]=w
def fixlt(h):  # '<' inside maths -> \lt so the browser doesn't read it as a tag
    return re.sub(r'(\$\$?)(.+?)\1',lambda m:m.group(1)+re.sub(r'<(?!/?(?:br|b|p|sub|sup)\b)',r'\\lt ',m.group(2))+m.group(1),h,flags=re.S)
add={}; fails={}
for f in glob.glob('out/*.jsonl'):
    for l in open(f):
        r=json.loads(l); img=r['img']
        if r['verdict']=='site_ok' and W[img]['cand']: add[img]=W[img]['cand']
        elif r['verdict']=='generated' and r.get('html'): add[img]='<p class="gen">✦ Solution written by AI and checked against the answer key</p>'+fixlt(r['html'])
        elif r['verdict']=='fail': fails[img]=r.get('note','')
by={}
for img,h in add.items(): by.setdefault(img[:-4].rsplit('_',1)[0],{})[img]=h
for b,d in by.items():
    p=f'{SOL}/{b}.json'; S=json.load(open(p)); S.update(d)
    json.dump(S,open(p,'w'),ensure_ascii=False,separators=(',',':'))
json.dump(fails,open('fails.json','w'),indent=1)
print("merged",len(add),"| fails",len(fails))
