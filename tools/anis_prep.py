import sctext,glob,os,re,json,sys
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
CODE=re.compile(r'(\$[A-Za-z]+[0-9]*/|%[-0-9.]*[dsfcx%]|\n|\r|\\n)')
JP=re.compile(r'[぀-ヿ㐀-鿿＀-￯]')
bases=sorted(set(os.path.basename(f)[:-4] for f in glob.glob('sc4dec/*.msj') if not os.path.basename(f).startswith('waza')))
segs=[];index={}
for b in bases:
    _,j=sctext.parse_ms(open(f'sc4dec/{b}.msj','rb').read())
    for i,s in enumerate(j):
        s=s.decode('utf-8')
        parts=CODE.split(s)
        for k,p in enumerate(parts):
            if k%2==0 and JP.search(p):
                key=p.strip()
                if key not in index:
                    index[key]=len(segs); segs.append(key)
open(os.path.join(OUT,'sc4_ja.txt'),'w',encoding='utf-8',newline='\n').write('\n'.join(segs)+'\n')
json.dump({'bases':bases},open(os.path.join(OUT,'sc4_meta.json'),'w'))
print(len(segs), sum(len(s) for s in segs))
