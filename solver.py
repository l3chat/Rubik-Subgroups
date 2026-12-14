"""Thistlethwaite, 3x3x3. Python 3.8+. Input: scramble from solved."""
import sys
from itertools import permutations
from functools import lru_cache

C = 'URF UFL ULB UBR DFR DLF DBL DRB'.split()
E = 'UR UF UL UB DR DF DL DB FR FL BL BR'.split()
I = (tuple(range(8)), (0,)*8, tuple(range(12)), (0,)*12)
# Each row gives the source position of every destination.
def turn(c,e,t='00000000',flips=()):
    return tuple(map(int,c)),tuple(map(int,t)),tuple(int(i,16) for i in e),tuple(int(i in flips) for i in range(12))
def apply(s,m):
    c,t,e,f=s
    a,b,d,h=m
    return (tuple(c[i] for i in a),tuple((t[i]+j)%3 for i,j in zip(a,b)),
            tuple(e[i] for i in d),tuple(f[i]^j for i,j in zip(d,h)))
Q=dict(U=turn('30124567','3012456789ab'),
       D=turn('01235674','0123567489ab'),
       R=turn('41207563','8123b56749a0','20011002'),
       L=turn('02634157','01a34597826b','01200210'),
       F=turn('15230467','0923486715ab','12002100',(1,5,8,9)),
       B=turn('01374526','012b456a8937','00120021',(3,7,10,11)))
M={}
for face,q in Q.items():
    p=I
    for suffix in ('','2',"'"):
        p=apply(p,q)
        M[face+suffix]=p
    assert apply(p,q)==I
def inv(m):
    return m if m.endswith('2') else m[0] if len(m)==2 else m+"'"
def run(s,word):
    for m in word:
        s=apply(s,M[m])
    return s
def moves(k):
    return [m for m in M if m.endswith('2') or m[0] in ('UDRLFB','UDRL','UD','')[k]]
@lru_cache(None)
def classes():
    # Orbit of the identity on corners under half turns.
    H=[I[0]]
    seen=set(H)
    for c in H:
        for m in moves(3):
            p=tuple(c[i] for i in M[m][0])
            if p not in seen:
                seen.add(p)
                H.append(p)
    assert len(H)==96
    ids={}
    for c in permutations(range(8)):
        if c not in ids:
            for h in H:
                ids[tuple(h[i] for i in c)]=c
    assert len(set(ids.values()))==420
    return ids
def key(k,s):
    c,t,e,f=s
    if k==0: return f
    if k==1: return t,tuple(i>=8 for i in e)
    if k==2: return classes()[c],tuple(i%2 for i in e[:8])
    return c,e
def phase(k,s):
    # Alternate full layers. Store one representative and path per class.
    start,end=key(k,s),key(k,I)
    if start==end: return []
    fronts=[[(s,[])],[(I,[])]]
    paths=[{start:[]},{end:[]}]
    side=0
    allowed=moves(k)
    while all(fronts):
        layer=[]
        for state,path in fronts[side]:
            for m in allowed:
                nxt=apply(state,M[m])
                j=key(k,nxt)
                if j in paths[side]: continue
                new=path+[m]
                paths[side][j]=new
                if j in paths[1-side]:
                    return paths[0][j]+[inv(x) for x in reversed(paths[1][j])]
                layer.append((nxt,new))
        fronts[side]=layer
        side=1-side
    raise ValueError('Unreachable')
def solve(word,initial=I):
    s=run(initial,word)
    for k in range(4):
        path=phase(k,s)
        s=run(s,path)
        assert all(key(i,s)==key(i,I) for i in range(k+1))
        yield path,s
    assert s==I
example="R U2 F' L2 D B R2 U' L F2 D' R F U B2 L' D2 F'".split()
if __name__=='__main__':
    word=' '.join(sys.argv[1:]).replace('’',"'").split() or example
    if any(m not in M for m in word): sys.exit("Use U D F B R L with optional 2 or apostrophe.")
    print('Scramble:',*word)
    total=0
    for i,(path,state) in enumerate(solve(word),1):
        print('G%d (%d):'%(i,len(path)),*path,flush=True)
        total+=len(path)
    print('Solved in',total,'HTM')
