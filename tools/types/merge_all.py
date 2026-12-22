import json,glob,os,re
out={}
# trial chapters
fam=json.load(open('families.json'))
for b in fam:
    L=json.load(open(f'labels_{b}.json')); out[b]={"types":L["types"],"q":L["q"],"fam":fam[b]}
doubt=[]; notes=[]
files=sorted(glob.glob('labels/*.json'))
by={}
import subprocess
for f in files:
    if not subprocess.run(['python3','/home/claude/types/check_labels.py',f],capture_output=True,text=True).stdout.startswith('OK'): print('skip (incomplete):',f); continue
    L=json.load(open(f)); by.setdefault(L["chapter"],[]).append((f,L))
J=json.load(open('jobs.json')); split={j['items'][0]['chapter'] for j in J['B']}
for ch,parts in by.items():
    if ch in split and len(parts)<2: continue   # wait for both halves
    parts.sort(key=lambda x:x[0])
    T={}; Q={}; F={}
    for f,L in parts:
        for k,v in L["types"].items(): T.setdefault(k,v)
        Q.update({str(k):v for k,v in L["q"].items()})
        for name,m in L.get("fam",[]): F.setdefault(name.strip(),[]).extend(m)
        for n,why in L.get("doubtful_keys",[]): doubt.append((ch,n,why))
        if L.get("notes"): notes.append((ch,L["notes"]))
    out[ch]={"types":T,"q":Q,"fam":[[k,sorted(set(v))] for k,v in F.items() if len(set(v))>=2],"parts":len(parts)}
open('/home/claude/mocktest/types.js','w').write("window.QTYPES="+json.dumps({k:{kk:vv for kk,vv in v.items() if kk!="parts"} for k,v in out.items()},ensure_ascii=False,separators=(',',':'))+";")
json.dump({"doubtful_keys":doubt,"notes":notes},open('review.json','w'),indent=1,ensure_ascii=False)
print(len(out),"chapters in types.js;",len(doubt),"doubtful keys;",sum(len(v["q"]) for v in out.values()),"questions labelled")
