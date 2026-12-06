import sys,hashlib
from vcdiff import rint
A,K,P=sys.argv[1:4]
d=open(P,'rb').read(); p=5; fa=open(A,'rb'); fk=open(K,'rb'); t=0; nw=0; chk=0; bad=0
fa.seek(0,2); size=fa.tell()
while p<len(d):
    p+=1; sl,p=rint(d,p); sp,p=rint(d,p); dl,p=rint(d,p); e=p+dl
    tl,p=rint(d,p); p+=1; ld,p=rint(d,p); li,p=rint(d,p); la,p=rint(d,p)
    data=d[p:p+ld]; ins=d[p+ld:p+ld+li]; ad=d[p+ld+li:p+ld+li+la]; p=e
    assert sp==t; nw+=1
    if ld:
        fa.seek(sp); src=fa.read(sl); out=bytearray(); dp=ip=ap=0
        while ip<len(ins):
            c=ins[ip]; ip+=1; n,ip=rint(ins,ip)
            if c==1: out+=data[dp:dp+n]; dp+=n
            else: a,ap=rint(ad,ap); out+=src[a:a+n]
        fk.seek(t); chk+=1
        if bytes(out)!=fk.read(tl): bad+=1
    else:
        ip=0; c=ins[0]; n,_=rint(ins,1); a,_=rint(ad,0); assert c==19 and n==tl and a==0
    t+=tl
print('windows',nw,'checked',chk,'bad',bad,'total',t,size)
