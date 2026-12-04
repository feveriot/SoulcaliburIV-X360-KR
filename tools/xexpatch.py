import struct
from Crypto.Cipher import AES
RK=bytes.fromhex('20B185A59D28FDC340583FBB0896BF91')
def layout(d):
    pe_off=struct.unpack('>I',d[8:12])[0]; sec=struct.unpack('>I',d[16:20])[0]; nh=struct.unpack('>I',d[20:24])[0]
    hd={}
    for i in range(nh):
        k,v=struct.unpack('>II',d[24+i*8:32+i*8]); hd[k]=v
    v=hd[0x3FF]; sz,et,ct=struct.unpack('>IHH',d[v:v+8])
    blocks=[struct.unpack('>II',d[v+8+i*8:v+16+i*8]) for i in range((sz-8)//8)]
    sk=AES.new(RK,AES.MODE_ECB).decrypt(d[sec+0x150:sec+0x160])
    return pe_off,sk,blocks
def patch_xex(d, patches):
    """patches: {pe_offset: bytes}"""
    pe_off,sk,blocks=layout(d)
    body=d[pe_off:]; n=len(body)//16*16
    plain=bytearray(AES.new(sk,AES.MODE_CBC,b'\0'*16).decrypt(body[:n]))
    # map pe offset -> compressed offset
    for peo,data in patches.items():
        img=0; comp=0; done=False
        for ds,zs in blocks:
            if img<=peo and peo+len(data)<=img+ds:
                c=comp+(peo-img); plain[c:c+len(data)]=data; done=True; break
            img+=ds+zs; comp+=ds
        assert done, hex(peo)
    enc=AES.new(sk,AES.MODE_CBC,b'\0'*16).encrypt(bytes(plain))
    return d[:pe_off]+enc+body[n:]
