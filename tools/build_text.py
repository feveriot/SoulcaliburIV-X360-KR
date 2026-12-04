import sctext,re,os,glob,json,collections
A=os.path.expanduser('~/mnt/Chatgpt_Translate/SC4_Xbox360_KR/')
CODE=re.compile(r'(\$[A-Za-z]+[0-9]*/|%[-0-9.]*[dsfcx%]|\n|\r|\\n)')
JP=re.compile(r'[぀-ヿ㐀-鿿＀-￯]')
tr={}
for a,b in (('sc4_ja.txt','sc4_ko.txt'),('sc4_ja2.txt','sc4_ko2.txt')):
    if os.path.exists(A+'anis/'+b):
        tr.update(zip(open(A+'anis/'+a,encoding='utf-8').read().split('\n'),open(A+'anis/'+b,encoding='utf-8').read().split('\n')))
for l in open(A+'glossary/sc4_override.tsv',encoding='utf-8'):
    l=l.rstrip('\n')
    if '\t' in l: a,b=l.split('\t'); tr[a]=b
FIX=[('쏘울 캘리버','소울칼리버'),('서울 캘리버','소울칼리버'),('소울 캘리버','소울칼리버'),('서울','소울'),('쏘울','소울'),('스탠','스턴'),('솔게이지','소울 게이지'),('서명해','로그인해'),('서명하지','로그인하지'),('성냥','매치'),('플레이스테이온 네트웍','PLAYSTATION®Network'),('플레이스테이온','PLAYSTATION'),('기표','기술표')]
def fix(s):
    for a,b in FIX: s=s.replace(a,b)
    return s
def conv(s):
    parts=CODE.split(s); out=[]
    for k,p in enumerate(parts):
        if k%2==0 and JP.search(p):
            key=p.strip(); lead=p[:len(p)-len(p.lstrip())]; trail=p[len(p.rstrip()):]
            out.append(lead+fix(tr.get(key,key))+trail)
        else: out.append(p)
    return ''.join(out)
def build(strings):
    cnt=len(strings); offs=[];blob=bytearray()
    for s in strings: offs.append(len(blob)); blob+=s+b'\0'
    import struct
    return struct.pack('>II',1,cnt)+struct.pack('>%dI'%cnt,*offs)+bytes(blob)
res={}
for fn in sorted(glob.glob('sc4dec/*.msj')):
    b=os.path.basename(fn)[:-4]
    v,j=sctext.parse_ms(open(fn,'rb').read())
    if b.startswith('waza'):
        _,u=sctext.parse_ms(open(f'sc4dec/{b}.msu','rb').read()); new=[x.decode() for x in u]
    else:
        new=[conv(x.decode()) for x in j]
    res[b]=new
import struct
d=open('sc4/cdata/text/regtext_j.dtp','rb').read()
n=struct.unpack('>I',d[:4])[0]; offs=list(struct.unpack('>%dI'%n,d[4:4+4*n]))+[len(d)]
for i in range(n):
    sub=d[offs[i]:offs[i+1]]; ff=sub.find(b'\xff\xff\xff\xff'); p,ok,m=sctext.decrypt(sub[:ff+4]); _,s2=sctext.parse_ms(p)
    res['regtext_j#%d'%i]=[conv(x.decode()) for x in s2]
json.dump(res,open('sc4_ko_strings.json','w',encoding='utf-8'),ensure_ascii=False)
allt=''.join(''.join(v) for v in res.values())
hang=sorted(set(c for c in allt if '가'<=c<='힣'))
left=collections.Counter(c for c in allt if re.match(r'[぀-ヿ一-鿿]',c))
print('hangul syllables',len(hang)); print('leftover jp chars',len(left),left.most_common(30))
