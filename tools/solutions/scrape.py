import json,re,glob,os,sys,subprocess,time
from concurrent.futures import ThreadPoolExecutor
C=json.loads(open('/home/claude/mocktest/classes.js').read().split('=',1)[1].rstrip(';'))
def explanation(h):
    i=h.find('<h2 class="q-section-title">Explanation</h2>')
    if i<0: return None
    j=h.find('<div class="question q-prose">',i)
    if j<0: return None
    j+=len('<div class="question q-prose">'); depth=1; k=j
    for m in re.finditer(r'<(/?)div\b',h[j:]):
        depth+= -1 if m.group(1) else 1
        if depth==0: k=j+m.start(); break
    return h[j:k].strip()
def answer(h):
    m=re.search(r'data-correct="([^"]+)"',h) or re.search(r'"correct(?:Option|Answer)"\s*:\s*"([^"]+)"',h)
    return m.group(1) if m else None
def fetch(url):
    for t in range(3):
        r=subprocess.run(['curl','-s','--max-time','40','https://questions.examside.com'+url],capture_output=True,text=True)
        if r.returncode==0 and 'q-section' in r.stdout: return r.stdout
        time.sleep(2+t*3)
    return r.stdout
deadline=time.time()+float(sys.argv[1]) if len(sys.argv)>1 else 1e18
for f in sorted(glob.glob('lists/*.json')):
    b=os.path.basename(f)[:-5]
    if C.get(b,0)==-1: continue
    out=f'raw/{b}.jsonl'; done=set()
    if os.path.exists(out): done={json.loads(l)['url'] for l in open(out)}
    todo=[x for x in json.load(open(f)) if x['url'] not in done]
    if not todo: continue
    with open(out,'a') as fo, ThreadPoolExecutor(6) as ex:
        for x,h in zip(todo,ex.map(lambda x:fetch(x['url']),todo)):
            e=explanation(h or '')
            imgs=re.findall(r'<img[^>]+src="([^"]+)"',e or '')
            fo.write(json.dumps({"url":x['url'],"i":x['i'],"tag":x['tag'],"exp":e,"imgs":imgs})+"\n"); fo.flush()
            if time.time()>deadline: print("time limit; stopping"); sys.exit(0)
    print(b,len(todo),flush=True)
print("ALL DONE")
