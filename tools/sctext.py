import struct,sys
def rotr16(x,n): x&=0xffff; return ((x>>n)|(x<<(16-n)))&0xffff
def decrypt(d, magic=b'sc4-text'):
    n=d.find(b'\xff\xff\xff\xff')
    body=n-11
    raw=d[body]|(d[body+1]<<8)
    key=rotr16(raw,3)^0xEB7D
    st=key; cks=0xA21F; out=bytearray()
    for b in d[:body]:
        p=(b^st)&0xff; out.append(p); cks=(cks+15*p)&0xffff
        st=(rotr16(st,1)*5+1)&0xffff
    st=raw; m=bytearray()
    for b in d[body+2:body+2+len(magic)]:
        m.append((b^st)&0xff); st=(rotr16(st,5)*5+1)&0xffff
    return bytes(out), cks==key, bytes(m)
def encrypt(p, magic=b'sc4-text'):
    cks=0xA21F
    for b in p: cks=(cks+15*b)&0xffff
    key=cks; raw=rotr16(key^0xEB7D,13)  # inverse of rotr3
    st=key; out=bytearray()
    for b in p:
        out.append((b^st)&0xff); st=(rotr16(st,1)*5+1)&0xffff
    out+=bytes([raw&0xff,raw>>8]); st=raw
    for c in magic:
        out.append((c^st)&0xff); st=(rotr16(st,5)*5+1)&0xffff
    out+=b'\x00\xff\xff\xff\xff'
    return bytes(out)
def parse_ms(p):
    ver,cnt=struct.unpack('>II',p[:8]); offs=struct.unpack('>%dI'%cnt,p[8:8+4*cnt]); base=8+4*cnt
    out=[]
    for o in offs:
        e=p.index(b'\0',base+o); out.append(p[base+o:e])
    return ver,out
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); p,ok,m=decrypt(d); print(ok,m,p[:16].hex())
    re=encrypt(p); print('roundtrip',re==d)
    v,s=parse_ms(p); print(v,len(s)); 
    for x in s[:15]: print(x.decode('utf-8','replace'))
