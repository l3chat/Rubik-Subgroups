from solver import *
import numpy as np
from pathlib import Path
N=dict(zip('URFDLB',np.vstack((np.eye(3,dtype=int)[[1,0,2]],-np.eye(3,dtype=int)[[1,0,2]]))))
def loc(a):
    return sum(N[x] for x in a)
def stickers(s):
    out={(tuple(n),tuple(n)):f for f,n in N.items()}
    for group,perm,ori in [(C,*s[:2]),(E,*s[2:])]:
        for pos,i,t in zip(group,perm,ori):
            for j,f in enumerate(pos):
                out[tuple(loc(pos)),tuple(N[f])]=group[i][(j-t)%len(pos)]
    return out
def rotate(a,f):
    n=N[f]
    return tuple(n*np.dot(n,a)-np.cross(n,a))
import os,subprocess,tempfile
os.chdir(Path(__file__).resolve().parent)
Path('img').mkdir(exist_ok=True)
colors=dict(zip('URFDLB',['#fbfcff','#e33d48','#10ad7e','#ffd038','#ff8a28','#3273d9']))
nums={f:i+1 for i,f in enumerate(N)}
up={f:N[{'U':'B','D':'F'}.get(f,'U')] for f in N}
def fields(word):
    st={k:(f,tuple(up[f])) for k,f in stickers(I).items()}
    for m in word:
        f=m[0]
        for _ in range(1 if len(m)==1 else 2 if m[1]=='2' else 3):
            st={(rotate(p,f),rotate(n,f)):(v,rotate(a,f)) for (p,n),(v,a) in st.items() if np.dot(p,N[f])==1 and p!=n} | {k:v for k,v in st.items() if np.dot(k[0],N[f])!=1 or k[0]==k[1]}
    assert {k:v[0] for k,v in st.items()}==stickers(run(I,word))
    return st
def render(name,title,word,mode=''):
    state=run(I,word)
    st=fields(word)
    # Reconstruct each tangent vector independently from two sticker normals.
    for (p,n),(f,w) in st.items():
        if p==n: continue
        v,m=next((v,m) for (q,m),(v,_) in st.items() if q==p and n!=m)
        src=np.array([N[f],N[v],np.cross(N[f],N[v])])
        dst=np.array([n,m,np.cross(n,m)])
        assert np.array_equal(up[f]@src.T@dst,w)
    if state==I: assert st==fields([])
    ink='#14283d'
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1860" viewBox="0 0 1600 1860"><rect width="1600" height="1860" fill="#eef3f6"/>']
    add=out.append
    def text(x,y,t,size,c=ink):
        add(f'<text x="{x}" y="{y}" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="{size}" fill="{c}">{t}</text>')
    text(800,72,title,46)
    for col in range(2):
        x=410+col*780
        text(x,138,['Цвета','Номера и направления'][col],32,'#16685f')
        for row,fs in enumerate(['UFR','DBL']):
            y=571+825*row
            add(f'<rect x="{x-378}" y="{y-403}" width="756" height="806" rx="32" fill="#fff"/>')
            sign=1-2*row
            P=np.array([[sign,0,-sign],[1/np.sqrt(3),-2/np.sqrt(3),1/np.sqrt(3)]])*104
            for f in fs:
                n=N[f];u=up[f];r=np.cross(u,n)
                a,b=P@r;c,d=P@(-u);X,Y=P@(1.5*n)+[x,y-14]
                add(f'<g transform="matrix({a/100} {b/100} {c/100} {d/100} {X} {Y})"><rect x="-150" y="-150" width="300" height="300" stroke="{ink}" stroke-width="2" fill="{ink}"/>')
                for i in [-1,0,1]:
                    for j in [-1,0,1]:
                        p=n+i*r-j*u
                        v,w=st[tuple(p),tuple(n)]
                        fill='#ffffff' if col else colors[v]
                        add(f'<g transform="translate({100*i} {100*j})"><rect x="-47" y="-47" width="94" height="94" rx="9" fill="{fill}"/>')
                        if col:
                            ang=round(np.degrees(np.arctan2(np.dot(w,r),np.dot(w,u))))
                            text(-12,16,nums[v],46)
                            add(f'<path transform="translate(24 0) rotate({ang})" d="M0 -15 L13 1 H4 V16 H-4 V1 H-13Z" fill="{ink}"/>')
                        tag=''
                        if abs(p).sum()==2:
                            if mode=='bad' and state[3][next(l for l,e in enumerate(E) if all(loc(e)==p))]: tag='×'
                            if mode=='edges': tag='XZY'[list(p).index(0)]
                        if mode=='corners' and abs(p).sum()==3: tag='A' if np.prod(p)==1 else 'B'
                        if tag:
                            add(f'<rect x="-46" y="-46" width="29" height="27" rx="5" fill="{ink}"/>')
                            text(-31,-24,tag,23,'white')
                        add('</g>')
                add('</g>')
            text(x,y+385,['Сверху U  ·  слева F  ·  справа R','Снизу D  ·  слева B  ·  справа L'][row],27)
    text(800,1833,'1  U       2  R       3  F       4  D       5  L       6  B',30)
    add('</svg>')
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/(name+'.svg')
        src.write_text(''.join(out),encoding='utf-8')
        subprocess.run(['inkscape',str(src),'-o',os.path.abspath('img/'+name+'.png')],check=True)
render('F','Один поворот F',['F'])
render('bad','Метка ×  /  Перевёрнутые рёбра',example,'bad')
render('edges','Три семейства рёбер',[],'edges')
render('corners','Две угловые тетрады',[],'corners')
word=example[:]
render('0','Начальная позиция',word)
for i,(path,s) in enumerate(solve(example),1):
    word+=path
    render(str(i),['','01   /   Рёбра ориентированы','02   /   Углы и экватор','03   /   Достаточно полуоборотов','04   /   Кубик собран'][i],word)
