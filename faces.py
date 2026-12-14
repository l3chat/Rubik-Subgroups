"""Read a physical cube, faces U R F D L B. See book.md, section 8."""
from solver import C,E,solve
from collections import Counter
corners=['U9 R1 F3','U7 F1 L3','U1 L1 B3','U3 B1 R3','D3 F9 R7','D1 L9 F7','D7 B9 L7','D9 R9 B7']
edges=['U6 R2','U8 F2','U4 L2','U2 B2','D6 R8','D2 F8','D4 L8','D8 B8','F6 R4','F4 L6','B6 L4','B4 R6']
def read_group(data,slots,names):
    p,t=[],[]
    for slot in slots:
        a=''.join(data[x] for x in slot.split())
        for i in range(len(a)):
            b=a[i:]+a[:i]
            if b in names:
                p.append(names.index(b))
                t.append(i)
                break
        else: raise ValueError(f'Неверные цвета {a} в позиции {slot}')
    if len(set(p))!=len(names): raise ValueError('Повтор детали')
    if sum(t)%len(a): raise ValueError('Нарушена сумма ориентаций')
    return tuple(p),tuple(t)
def parity(p):
    return sum(a>b for i,a in enumerate(p) for b in p[i+1:])%2
def parse(rows):
    data={}
    for f,row in zip('URFDLB',rows):
        row=''.join(row.upper().split())
        if len(row)!=9 or row[4]!=f: raise ValueError('Проверьте грань '+f)
        data.update({f+str(i):a for i,a in enumerate(row,1)})
    if Counter(data.values())!=Counter('URFDLB'*9): raise ValueError('Проверьте количество цветов')
    c,t=read_group(data,corners,C)
    e,r=read_group(data,edges,E)
    if parity(c)!=parity(e): raise ValueError('Разная чётность перестановок')
    return c,t,e,r
if __name__=='__main__':
    try:
        s=parse([input(f+' > ') for f in 'URFDLB'])
        for i,(path,_) in enumerate(solve([],initial=s),1):
            print('G%d (%d):'%(i,len(path)),*path,flush=True)
    except ValueError as ex: print('Ошибка:',ex)
