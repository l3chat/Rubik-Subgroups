"""Count G3 and verify the example using both input methods."""
from solver import *
from faces import parse
from operator import itemgetter
from collections import deque
if __name__=='__main__':
    rows='FBDLULUFR UFLFRBFDF FRBUFULDD BLRFDRDBR DULRLRBDU BLLDBBUUR'.split()
    assert parse(rows)==run(I,example)
    results=list(solve(example))
    assert [len(p) for p,s in results]==[6,8,9,10]
    # Check the transition to phase two against the diagram and printed mask.
    _, twists, edges, flips = results[0][1]
    assert not any(flips)
    assert twists == (0, 1, 1, 0, 1, 1, 2, 0)
    assert [pos for pos, piece in zip(E, edges) if piece >= 8] == ['UR', 'DB', 'FL', 'BL']
    assert [int(piece >= 8) for piece in edges] == [1,0,0,0, 0,0,0,1, 0,1,1,0]
    assert results[-1][1]==I
    turns=[itemgetter(*M[m][0],*(i+8 for i in M[m][2])) for m in moves(3)]
    start=bytes(range(20))
    seen={start}
    q=deque([start])
    depth=-1
    while q:
        depth+=1
        print(depth,len(q),len(seen),flush=True)
        for _ in range(len(q)):
            s=q.popleft()
            for turn in turns:
                t=bytes(turn(s))
                if t not in seen:
                    seen.add(t)
                    q.append(t)
    assert len(seen)==663552 and depth==15
