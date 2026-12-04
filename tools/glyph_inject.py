import json,struct,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
def textures(d):
    p=0x10; out=[]
    while p<len(d):
        tot,pad,dsz,hsz=struct.unpack('>IIIH',d[p:p+14]); mips,fmt,w,h=struct.unpack('>HHHH',d[p+0x10:p+0x18])
        out.append((p,tot,dsz,hsz,fmt,w,h)); p+=tot
        if tot==0: break
    return out
def swap16(b): return np.frombuffer(b,dtype='>u2').astype('<u2').tobytes()
def level1_kanji():
    out=[]
    for lead in range(0x88,0x99):
        for tr in range(0x40,0xFD):
            if tr==0x7F: continue
            code=(lead<<8)|tr
            if code<0x889F or code>0x9872: continue
            try: c=bytes([lead,tr]).decode('shift_jis')
            except: continue
            out.append(c)
    return out
FONT=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',100,index=1)
def render(ch):
    S=128; im=Image.new('L',(S,S),0); dr=ImageDraw.Draw(im)
    bb=dr.textbbox((0,0),ch,font=FONT); w=bb[2]-bb[0]; h=bb[3]-bb[1]
    # target box: 25px in 32 cell => 100px in 128, origin 12
    dr.text((12+(100-w)//2-bb[0], 12+(100-h)//2-bb[1]),ch,font=FONT,fill=255)
    return np.array(im.resize((32,32),Image.LANCZOS))
C_DARK=0x0841; C_WHITE=0xFFFF
def enc_block(px):  # px 4x4 uint8
    if px.max()<32: return struct.pack('<HHI',0,1,0xFFFFFFFF)
    idx=0
    for k,v in enumerate(px.flatten()):
        q=3 if v<32 else (0 if v<96 else (2 if v<192 else 1))
        idx|=q<<(2*k)
    return struct.pack('<HHI',C_DARK,C_WHITE,idx)
if __name__=='__main__':
    src,dst,strings_json,mapout=sys.argv[1:5]
    d=bytearray(open(src,'rb').read()); T=textures(d)
    pages=[bytearray(swap16(bytes(d[p+hsz:p+hsz+dsz]))) for (p,tot,dsz,hsz,fmt,w,h) in T]
    res=json.load(open(strings_json,encoding='utf-8'))
    allt=''.join(''.join(v) for v in res.values())
    hang=sorted(set(c for c in allt if '가'<=c<='힣'))
    K=level1_kanji(); assert K[0]=='亜' and len(K)==2965, (K[0],len(K))
    mp={}
    prev=[]
    for i,ch in enumerate(hang):
        cell=960+i; pg=cell//4096; c=cell%4096; cx=c%64; cy=c//64
        g=render(ch); prev.append(g)
        for by in range(8):
            for bx in range(8):
                blk=enc_block(g[by*4:by*4+4,bx*4:bx*4+4])
                bi=(cy*8+by)*512+(cx*8+bx)
                pages[pg][bi*8:bi*8+8]=blk
        mp[ch]=K[i]
    for (p,tot,dsz,hsz,fmt,w,h),pgd in zip(T,pages):
        d[p+hsz:p+hsz+dsz]=swap16(bytes(pgd))
    open(dst,'wb').write(d)
    json.dump(mp,open(mapout,'w',encoding='utf-8'),ensure_ascii=False)
    # preview
    rows=[np.hstack(prev[r*40:(r+1)*40]+[np.zeros((32,32),np.uint8)]*(40-len(prev[r*40:(r+1)*40]))) for r in range(0,(len(prev)+39)//40)]
    Image.fromarray(np.vstack(rows)).save(mapout.replace('.json','_preview.png'))
    print(len(hang),'glyphs injected')
