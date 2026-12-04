import struct,sys
from Crypto.Cipher import AES
RK=bytes.fromhex('20B185A59D28FDC340583FBB0896BF91')
def unpack(d):
    pe_off=struct.unpack('>I',d[8:12])[0]; sec=struct.unpack('>I',d[16:20])[0]; nh=struct.unpack('>I',d[20:24])[0]
    hd={}
    for i in range(nh):
        k,v=struct.unpack('>II',d[24+i*8:32+i*8]); hd[k]=v
    v=hd[0x3FF]; sz,et,ct=struct.unpack('>IHH',d[v:v+8])
    fk=d[sec+0x150:sec+0x160]; sk=AES.new(RK,AES.MODE_ECB).decrypt(fk)
    body=d[pe_off:]
    if et==1: body=AES.new(sk,AES.MODE_CBC,b'\0'*16).decrypt(body[:len(body)//16*16])
    assert ct==1
    out=bytearray(); p=0
    for i in range((sz-8)//8):
        ds,zs=struct.unpack('>II',d[v+8+i*8:v+16+i*8]); out+=body[p:p+ds]; out+=b'\0'*zs; p+=ds
    load=struct.unpack('>I',d[sec+0x110:sec+0x114])[0]
    return bytes(out),load,sk,hd
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); pe,load,sk,hd=unpack(d)
    open(sys.argv[2],'wb').write(pe); print(len(pe),hex(load),pe[:2],sk.hex(),hex(hd[0x10100]))
