import struct,sys,os
MAG=b"MICROSOFT*XBOX*MEDIA"
class XISO:
    def __init__(s,p):
        s.f=open(p,'rb')
        for off in (0,0x18300000,0xFD90000,0x2080000):
            s.f.seek(off+0x10000)
            if s.f.read(20)==MAG: s.base=off;break
        else: raise Exception('no xdvdfs')
        s.f.seek(s.base+0x10000+20); s.root,s.rsize=struct.unpack('<II',s.f.read(8))
    def walk(s,sec=None,size=None,path=''):
        if sec is None: sec,size=s.root,s.rsize
        s.f.seek(s.base+sec*2048); d=s.f.read(size); out=[]
        def node(o):
            if o*4+14>len(d): return
            l,r,st,sz,at,nl=struct.unpack('<HHIIBB',d[o*4:o*4+14])
            if l==0xFFFF: return
            nm=d[o*4+14:o*4+14+nl].decode('latin1')
            if l: node(l)
            if at&0x10:
                if sz: out.extend(s.walk(st,sz,path+nm+'/'))
            else: out.append((path+nm,st,sz))
            if r: node(r)
        node(0); return out
    def read(s,sec,off,n):
        s.f.seek(s.base+sec*2048+off); return s.f.read(n)
if __name__=='__main__':
    x=XISO(sys.argv[1]); print('base',hex(x.base))
    for p,st,sz in x.walk(): print(f'{sz:12d} {st:9d} {p}')
