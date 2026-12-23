import json,re,html,subprocess,time,sys
s=open('/home/claude/mocktest/data.js').read(); D=json.loads(s[s.index('=')+1:].strip().rstrip(';'))
ours={}
for q in D['q']:
    b,n=q[4].rsplit('_',1); ours.setdefault(b,{})[int(n[:-4])]=q[2]
tot=ok=0; report=[]
for b in sorted(ours):
    subj,ch=b.split('__'); f=f'lists/{b}.json'
    try: L=json.load(open(f))
    except Exception:
        h=subprocess.run(['curl','-s','--max-time','60',f'https://questions.examside.com/past-years/jee/mht-cet/{subj}/{ch}'],capture_output=True,text=True).stdout
        L=[]
        for m in re.finditer(r'<a class="preview-row" href="(/past-years/jee/question/[^"]+)">\s*<span class="preview-index">(\d+)</span>.*?<div class="preview-body">(.*?)</div>.*?<span class="badge[^"]*">([^<]*)</span>',h,re.S):
            L.append({"url":m.group(1),"i":int(m.group(2)),"stem":html.unescape(re.sub('<[^>]+>','',m.group(3)))[:160],"tag":html.unescape(m.group(4)).replace('MHT CET ','').strip()})
        json.dump(L,open(f,'w')); time.sleep(1)
    site={x["i"]:x for x in L}; O=ours[b]
    match=sum(1 for n,t in O.items() if n in site and site[n]["tag"]==t)
    tot+=len(O); ok+=match
    if match<len(O): report.append((b,len(O),len(site),match))
print("matched by number+shift:",ok,"of",tot)
for r in report: print(r)
