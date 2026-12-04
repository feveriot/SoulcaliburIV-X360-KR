import struct,sys,os
def unxor(b):
    if b[:4]==b'@UTF': return b
    o=bytearray(b); m=0x655f; t=0x4115
    for i in range(len(o)): o[i]^=m&0xff; m=(m*t)&0xffffffff
    return bytes(o)
def utf(b):
    b=unxor(b); assert b[:4]==b'@UTF',b[:4]
    tsz,rows_off,str_off,data_off,name_off,ncol,rowlen,nrows=struct.unpack('>IIIIIHHI',b[4:32])
    base=8
    def s(o): e=b.index(b'\0',base+str_off+o); return b[base+str_off+o:e].decode('latin1')
    cols=[];p=32
    for c in range(ncol):
        fl=b[p];p+=1; nm=s(struct.unpack('>I',b[p:p+4])[0]);p+=4
        st=fl&0xf0; ty=fl&0x0f; const=None
        if st==0x30:
            const,p=rd(b,p,ty,s,base,data_off)
        cols.append((nm,st,ty,const))
    rows=[]
    for r in range(nrows):
        p=base+rows_off+r*rowlen; row={}
        for nm,st,ty,const in cols:
            if st==0x50: row[nm],p=rd(b,p,ty,s,base,data_off)
            elif st==0x30: row[nm]=const
            else: row[nm]=None
        rows.append(row)
    return rows
def rd(b,p,ty,s,base,data_off):
    f={0:'>B',1:'>b',2:'>H',3:'>h',4:'>I',5:'>i',6:'>Q',7:'>q',8:'>f'}
    if ty in f:
        n=struct.calcsize(f[ty]); return struct.unpack(f[ty],b[p:p+n])[0],p+n
    if ty==0xa: return s(struct.unpack('>I',b[p:p+4])[0]),p+4
    if ty==0xb:
        o,l=struct.unpack('>II',b[p:p+8]); return b[base+data_off+o:base+data_off+o+l],p+8
    raise Exception('type %x'%ty)
def crilayla(d):
    usz,hoff=struct.unpack('<II',d[8:16]); hdr=d[0x10+hoff:0x10+hoff+0x100]
    out=bytearray(usz); src=d[:0x10+hoff]
    # bit reader backwards
    pos=len(src)-1; bits=0; nb=0
    def get(n):
        nonlocal pos,bits,nb
        v=0
        while n>0:
            if nb==0:
                bits=src[pos]; pos-=1; nb=8
            take=min(n,nb); v=(v<<take)|((bits>>(nb-take))&((1<<take)-1)); nb-=take; n-=take
        return v
    o=usz-1; end=0
    while o>=0:
        if get(1):
            off=get(13)+3; ln=3
            lv=[2,3,5,8]; i=0
            while True:
                v=get(lv[min(i,3)]); ln+=v
                if v!=(1<<lv[min(i,3)])-1: break
                i+=1
            for _ in range(ln):
                out[o]=out[o+off]; o-=1
                if o<0: break
        else:
            out[o]=get(8); o-=1
    return hdr+bytes(out)
def files(path):
    f=open(path,'rb'); d=f.read(0x800)
    assert d[:4]==b'CPK '
    l=struct.unpack('<I',d[8:12])[0]; f.seek(0x10); hdr=utf(f.read(l))[0]
    toc=hdr['TocOffset']; ct=hdr.get('ContentOffset')
    f.seek(toc); t=f.read(16); l=struct.unpack('<I',t[8:12])[0]; rows=utf(f.read(l))
    base=min(toc,ct) if ct else toc
    out=[]
    for r in rows:
        out.append((((r.get('DirName') or '')+'/'+r['FileName']).lstrip('/'),base+r['FileOffset'],r['FileSize'],r.get('ExtractSize')))
    return f,out
if __name__=='__main__':
    f,L=files(sys.argv[1])
    for n,o,s,e in L: print(n,o,s,e)

def itoc_files(path):
    f=open(path,'rb'); d=f.read(0x800); l=struct.unpack('<I',d[8:12])[0]; f.seek(0x10); h=utf(f.read(l))[0]
    f.seek(h['ItocOffset']); t=f.read(16); l=struct.unpack('<I',t[8:12])[0]; it=utf(f.read(l))[0]
    ent={}
    for key in ('DataL','DataH'):
        if it.get(key):
            for r in utf(it[key]): ent[r['ID']]=(r['FileSize'],r['ExtractSize'])
    al=h['Align']; off=h['ContentOffset']; out=[]
    for i in sorted(ent):
        s,e=ent[i]; out.append((i,off,s,e)); off+= (s+al-1)//al*al
    return f,out
