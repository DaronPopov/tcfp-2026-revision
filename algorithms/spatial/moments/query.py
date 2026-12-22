"""stdin: M061 header and big endian (S,E) pairs. No data source or generator."""
from struct import unpack,iter_unpack,pack
import sys

def answer(z,identity,d,t,c):
    if not (1<=d<=257 and 1<=t<=29 and -32768<=c<=32767 and
            len(z)==12+12*d and z[:12]==pack('>4sIHH',b'M061',identity,d,t)):
        raise ValueError('summary contract')
    out=[]
    for s,e in iter_unpack('>iq',z[12:]):
        if not (0<=e<=t*16384**2 and s*s<=t*e and (s-e)%2==0):
            raise ValueError('moment range')
        out.append(e-2*c*s+t*c*c)
    return out

if __name__=='__main__':
    z=sys.stdin.buffer.read(3097)
    identity,d,t,*targets=map(int,sys.argv[1:])
    for c in targets:
        sys.stdout.buffer.write(pack('>'+str(d)+'q',*answer(z,identity,d,t,c)))
