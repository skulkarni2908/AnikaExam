import json,os
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
IMG="/home/claude/mocktest/img/"
s=open('/home/claude/mocktest/data.js').read(); D=json.loads(s[s.index('=')+1:].strip().rstrip(';'))
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",22)
todo=[b for _,b in json.load(open('todo.json'))]
def run(base):
    qs=sorted([q for q in D['q'] if q[4].startswith(base+'_')],key=lambda q:q[1])
    d=f'sheets/{base}'; os.makedirs(d,exist_ok=True)
    for si in range(0,len(qs),6):
        out=f'{d}/s{si//6+1:03d}.jpg'
        if os.path.exists(out): continue
        ims=[]
        for q in qs[si:si+6]:
            im=Image.open(IMG+q[4]).convert('RGB'); im=im.resize((760,int(im.height*760/im.width)))
            lab=Image.new('RGB',(760,30),(255,235,150)); ImageDraw.Draw(lab).text((6,3),f"#{q[1]}  key {q[3]}",fill=(0,0,0),font=font); ims+=[lab,im]
        c=Image.new('RGB',(760,sum(i.height for i in ims)),'white'); y=0
        for i in ims: c.paste(i,(0,y)); y+=i.height
        c.save(out,quality=80)
    return base,len(qs)
with Pool(2) as p:
    for b,n in p.imap_unordered(run,todo): print(b,n,flush=True)
