import os,json,struct
W=4<<20; BS=4096
def vint(n):
    out=[n&0x7f]; n>>=7
    while n: out.append(0x80|(n&0x7f)); n>>=7
    return bytes(reversed(out))
def encode(A,B,diffs,out):
    size=os.path.getsize(A); assert size==os.path.getsize(B)
    dset=set(diffs); fb=open(B,'rb'); o=open(out,'wb')
    o.write(b'\xd6\xc3\xc4\x00\x00')
    for ws in range(0,size,W):
        wl=min(W,size-ws); data=bytearray(); inst=bytearray(); addr=bytearray()
        p=ws
        while p<ws+wl:
            ch = p in dset
            q=p
            while q<ws+wl and ((q in dset)==ch): q+=BS
            q=min(q,ws+wl)
            if ch:
                fb.seek(p); blob=fb.read(q-p); data+=blob; inst+=bytes([1])+vint(len(blob))
            else:
                inst+=bytes([19])+vint(q-p); addr+=vint(p-ws)
            p=q
        body=vint(wl)+b'\x00'+vint(len(data))+vint(len(inst))+vint(len(addr))+bytes(data)+bytes(inst)+bytes(addr)
        o.write(b'\x01'+vint(wl)+vint(ws)+vint(len(body))+body)
    o.close()
def rint(b,p):
    n=0
    while True:
        c=b[p]; p+=1; n=(n<<7)|(c&0x7f)
        if not c&0x80: return n,p
def decode_windows(A,patch):
    """yield (target_offset, bytes) per window; independent decoder for default table subset"""
    d=open(patch,'rb').read(); assert d[:4]==b'\xd6\xc3\xc4\x00' and d[4]==0
    p=5; fa=open(A,'rb'); t=0
    while p<len(d):
        wi=d[p]; p+=1
        sl,p=rint(d,p); sp,p=rint(d,p); fa.seek(sp); src=fa.read(sl)
        dl,p=rint(d,p); e=p+dl
        tl,p=rint(d,p); di=d[p]; p+=1
        ld,p=rint(d,p); li,p=rint(d,p); la,p=rint(d,p)
        data=d[p:p+ld]; ins=d[p+ld:p+ld+li]; ad=d[p+ld+li:p+ld+li+la]; p=e
        out=bytearray(); dp=0; ip=0; ap=0
        while ip<len(ins):
            code=ins[ip]; ip+=1
            n,ip=rint(ins,ip)
            if code==1: out+=data[dp:dp+n]; dp+=n
            elif code==19:
                a,ap=rint(ad,ap); out+=src[a:a+n]
            else: raise ValueError(code)
        assert len(out)==tl
        yield t,bytes(out); t+=tl
