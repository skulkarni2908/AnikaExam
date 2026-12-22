import json,sys,os
s=open('/home/claude/mocktest/data.js').read(); D=json.loads(s[s.index('=')+1:].strip().rstrip(';'))
nums={}
for q in D['q']:
    b,n=q[4].rsplit('_',1); nums.setdefault(b,[]).append(int(n[:-4]))
def prompt(job):
    lines=[]
    for it in job["items"]:
        ns=sorted(nums[it["chapter"]]); a,b=it["range"]; i0=ns.index(a); i1=ns.index(b)
        s0,s1=i0//6+1,i1//6+1; part=f"__part{it['part']}" if it.get("part") else ""
        extra=""
        if it.get("part")==2: extra=f" This is the SECOND half of the chapter: first read the existing types/families in /home/claude/types/labels/{it['chapter']}__part1.json and reuse them (rule in the brief)."
        lines.append(f"- Chapter `{it['chapter']}`: questions #{a}–#{b} ({i1-i0+1} questions), sheets s{s0:03d}.jpg to s{s1:03d}.jpg in /home/claude/types/sheets/{it['chapter']}/ (the first/last sheet may include a few questions outside your range: label only #{a}–#{b}). Output: /home/claude/types/labels/{it['chapter']}{part}.json, with \"range\": [{a}, {b}].{extra}")
    return ("Read /home/claude/types/AGENT_BRIEF.md first and follow it exactly. Your assignment:\n"+"\n".join(lines)+
      "\nDo the chapters one at a time and write each output file as you go. Do not modify any other files. Work carefully: read every sheet in your range.")
if __name__=="__main__":
    J=json.load(open('jobs.json')); stage,i=sys.argv[1],int(sys.argv[2]); print(prompt(J[stage][i]))
