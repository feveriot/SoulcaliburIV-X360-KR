import struct,sys,os
MAG=b"MICROSOFT*XBOX*MEDIA"
class XISO:
    def __init__(s,p,mode='rb'):
        s.f=open(p,mode)
        for off in (0,0x18300000,0xFD90000,0x2080000):
            s.f.seek(off+0x10000)
            if s.f.read(20)==MAG: s.base=off;break
        s.f.seek(s.base+0x10000+20); s.root,s.rsize=struct.unpack('<II',s.f.read(8))
    def walk(s,sec=None,size=None,path=''):
        if sec is None: sec,size=s.root,s.rsize
        s.f.seek(s.base+sec*2048); d=s.f.read(size); out=[]
        def node(o):
            l,r,st,sz,at,nl=struct.unpack('<HHIIBB',d[o*4:o*4+14])
            if l==0xFFFF: return
            nm=d[o*4+14:o*4+14+nl].decode('latin1')
            if l: node(l)
            if at&0x10:
                if sz: out.extend(s.walk(st,sz,path+nm+'/'))
            else: out.append((path+nm,st,sz,s.base+sec*2048+o*4))
            if r: node(r)
        node(0); return out
def patch(iso,repl):
    x=XISO(iso,'r+b'); ents={p:(st,sz,de) for p,st,sz,de in x.walk()}
    for path,data in repl.items():
        st,sz,de=ents[path]; cap=(sz+2047)//2048*2048
        assert len(data)<=cap,(path,len(data),cap)
        x.f.seek(x.base+st*2048); x.f.write(data+b'\0'*(cap-len(data)))
        x.f.seek(de+8); x.f.write(struct.pack('<I',len(data)))
        print('patched',path,sz,'->',len(data))
    x.f.close()
