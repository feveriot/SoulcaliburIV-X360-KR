import json,sctext,struct,os
res=json.load(open('sc4_ko_strings.json',encoding='utf-8')); mp=json.load(open('hangul_map.json',encoding='utf-8'))
tbl=str.maketrans(mp)
SYSUI={('creation',597),('creation',598),('creation',638),('regtext_j#0',101),('regtext_j#0',102)}
os.makedirs('out_msj',exist_ok=True); rep=[]
regs={}
for b,strs in res.items():
    enc=[(s if (b,i) in SYSUI else s.translate(tbl)).encode('utf-8') for i,s in enumerate(strs)]
    cnt=len(enc); offs=[];blob=bytearray()
    for s in enc: offs.append(len(blob)); blob+=s+b'\0'
    ver=0 if '#' in b else sctext.parse_ms(open(f'sc4dec/{b}.msj','rb').read())[0]
    plain=struct.pack('>II',ver,cnt)+struct.pack('>%dI'%cnt,*offs)+bytes(blob)
    ct=sctext.encrypt(plain)
    p2,ok,m=sctext.decrypt(ct); assert ok and p2==plain
    if '#' in b: regs[int(b.split('#')[1])]=ct; continue
    open(f'out_msj/{b}.msj','wb').write(ct)
    rep.append((b,len(ct)))
json.dump(rep,open('out_msj/sizes.json','w'))

if regs:
    n=len(regs); hdr=0x80; body=bytearray(); offs=[]
    for i in range(n):
        offs.append(hdr+len(body)); body+=regs[i]; body+=b'\0'*((-len(body))%0x80)
    out=struct.pack('>I',n)+struct.pack('>%dI'%n,*offs); out+=b'\0'*(hdr-len(out))
    open('out_msj/regtext_j.dtp','wb').write(out+bytes(body)); print('regtext',len(out)+len(body))
