import json,sys,os
from PIL import Image,ImageDraw,ImageFont
IMG="/home/claude/mocktest/img/"
d=json.load(open('/home/claude/mocktest/data.js').read and None or None) if False else None
s=open('/home/claude/mocktest/data.js').read(); D=json.loads(s[s.index('=')+1:].strip().rstrip(';'))
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",22) if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") else ImageFont.load_default()
for base in sys.argv[1:]:
    qs=sorted([q for q in D['q'] if q[4].startswith(base+'_')],key=lambda q:q[1])
    os.makedirs(f'sheets/{base}',exist_ok=True); per=6
    for si in range(0,len(qs),per):
        ims=[]
        for q in qs[si:si+per]:
            im=Image.open(IMG+q[4]).convert('RGB'); w=760; im=im.resize((w,int(im.height*w/im.width)))
            lab=Image.new('RGB',(w,30),(255,235,150)); ImageDraw.Draw(lab).text((6,3),f"#{q[1]}  key {q[3]}",fill=(0,0,0),font=font)
            ims+= [lab,im]
        H=sum(i.height for i in ims); c=Image.new('RGB',(760,H),'white'); y=0
        for i in ims: c.paste(i,(0,y)); y+=i.height
        c.save(f'sheets/{base}/s{si//per+1:02d}.jpg',quality=80)
    print(base,len(qs),'questions',(len(qs)+per-1)//per,'sheets')
