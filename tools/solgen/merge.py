import json,glob,re,os
SOL='/home/claude/mocktest/sol'
W={}
for f in glob.glob('work/*.json'):
    if f.endswith('all.json') or 'regen' in f or 'recheck' in f: continue
    for w in json.load(open(f)): W[w['img']]=w
def fixtex(h):  # KaTeX has no \cosec; also undo doubled backslashes before it
    return re.sub(r'\\{1,2}cosec(?![a-z])',r'\\operatorname{cosec}',h)
def fixlt(h):  # '<' inside maths -> \lt so the browser doesn't read it as a tag
    return re.sub(r'(\$\$?)(.+?)\1',lambda m:m.group(1)+re.sub(r'<(?!/?(?:br|b|p|sub|sup)\b)',r'\\lt ',m.group(2))+m.group(1),h,flags=re.S)
SUSPECT=re.compile(r"none of the (given |four )?(options|values|choices)|not (among|one of) the (given )?options|no option matches|doesn.?t match (any|the key)|does not match (any|the key)|none matches",re.I)
add={}; fails={}
for f in sorted(glob.glob('out/*.jsonl'),key=lambda f:'regen' in f):
    for l in open(f):
        r=json.loads(l); img=r['img']
        if r['verdict']=='site_ok' and W[img]['cand']: add[img]=fixtex(W[img]['cand'])
        elif r['verdict']=='generated' and r.get('html') and SUSPECT.search(re.sub(r'<[^>]+>',' ',r['html'])): fails[img]='auto: solution text says no option matches'
        elif r['verdict']=='generated' and r.get('html'): add[img]='<p class="gen">✦ Solution written by AI and checked against the answer key</p>'+fixtex(fixlt(r['html']))
        elif r['verdict']=='fail': fails[img]=r.get('note','')
import os
if os.path.exists('manual.json'):
    for img,h in json.load(open('manual.json')).items(): add[img]='<p class="gen">✦ Solution written by AI and checked against the answer key</p>'+h; fails.pop(img,None)
by={}
for img,h in add.items(): by.setdefault(img[:-4].rsplit('_',1)[0],{})[img]=h
for b,d in by.items():
    p=f'{SOL}/{b}.json'; S=json.load(open(p)); S.update(d)
    json.dump(S,open(p,'w'),ensure_ascii=False,separators=(',',':'))
json.dump(fails,open('fails.json','w'),indent=1)
print("merged",len(add),"| fails",len(fails))
