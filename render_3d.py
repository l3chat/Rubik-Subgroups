"""Render both views, with one physical arrow per edge cubie."""
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from solver import C, E, I, M, example, run, solve

ROOT = Path(__file__).resolve().parent
N = dict(zip('URFDLB', np.vstack((np.eye(3, dtype=int)[[1, 0, 2]],
                                  -np.eye(3, dtype=int)[[1, 0, 2]]))))
colors = dict(zip('URFDLB', ['#fbfcff', '#e33d48', '#10ad7e', '#ffd038', '#ff8a28', '#3273d9']))
marks = {'U': '#75c9f8', 'D': '#ffd038'}
symbols = {'F': '+', 'B': '−', 'L': 'L', 'R': 'R'}
up = {f: N[{'U': 'B', 'D': 'F'}.get(f, 'U')] for f in N}
face_for = {tuple(n): f for f, n in N.items()}
ink = '#14283d'
red = '#c3233f'


def loc(a):
    return sum(N[x] for x in a)


def stickers(s):
    out = {(tuple(n), tuple(n)): f for f, n in N.items()}
    for group, perm, ori in [(C, *s[:2]), (E, *s[2:])]:
        for pos, i, t in zip(group, perm, ori):
            for j, f in enumerate(pos):
                out[tuple(loc(pos)), tuple(N[f])] = group[i][(j-t) % len(pos)]
    return out


def rotate(a, f):
    n = N[f]
    return tuple(n*np.dot(n, a) - np.cross(n, a))


# The first face in each name is the primary one. Swapping the two
# normals negates the tangent. The same convention applies to all slots.
reference = {tuple(loc(a+b)): tuple(np.cross(N[a], N[b])) for a, b in E}
edge_at = {tuple(loc(e)): i for i, e in enumerate(E)}


quarter_turns = {'': 1, '2': 2, "'": 3}


def symbol_angles(st):
    """Reconstruct each glyph's local clockwise angle from the rigid cubie."""
    angles = {}
    for (p, n), src in st.items():
        if src not in symbols:
            continue
        if p == n:  # Ordinary cube: the centre is a fixed reference.
            angles[p, n] = 0
            continue
        # Two sticker normals determine a proper rotation, including twist.
        m = next(k for q, k in st if q == p and k != n)
        a, b = N[src], N[st[p, m]]
        before = np.array([a, b, np.cross(a, b)])
        after = np.array([n, m, np.cross(n, m)])
        top = up[src] @ before.T @ after
        local_up = up[face_for[n]]
        right = np.cross(local_up, n)
        axes = (local_up, right, -local_up, -right)
        angles[p, n] = 90 * next(i for i, axis in enumerate(axes)
                                 if np.array_equal(top, axis))
    return angles


def fields(word):
    """Transport stickers and arrows separately, then check against the solver."""
    st = stickers(I)
    arrows = reference.copy()
    for move in word:
        f = move[0]

        def turn(p, v):
            return (rotate(p, f), rotate(v, f)) if np.dot(p, N[f]) == 1 else (p, v)

        for _ in range(quarter_turns[move[1:]]):
            st = {turn(p, n): v for (p, n), v in st.items()}
            arrows = dict(turn(p, v) for p, v in arrows.items())
    state = run(I, word)
    assert st == stickers(state)
    assert arrows.keys() == reference.keys()
    for p, v in arrows.items():
        bit = state[3][edge_at[p]]
        assert np.dot(v, reference[p]) == 1 - 2*bit
    return state, st, arrows


def edge_family(p):
    return 'XYZ'[list(p).index(0)]


def check():
    assert {e for e in E if edge_family(loc(e)) == 'Y'} == {'FR', 'FL', 'BL', 'BR'}
    assert {e for e in E if edge_family(loc(e)) == 'X'} == {'UF', 'UB', 'DF', 'DB'}
    assert all(reference[p] == reference[tuple(-np.array(p))] for p in reference)
    for m in M:
        fields([m])
        angles = symbol_angles(stickers(M[m]))
        assert len(angles) == 36
        # Independently carry the top of each printed mark through the move.
        for (p, n), src in stickers(I).items():
            if src not in symbols:
                continue
            top = tuple(up[src])
            if p != n and np.dot(p, N[m[0]]) == 1:
                for _ in range(quarter_turns[m[1:]]):
                    p, n, top = (rotate(v, m[0]) for v in (p, n, top))
            face = face_for[n]
            drawn_top = tuple(up[face])
            for _ in range(angles[p, n] // 90):
                drawn_top = rotate(drawn_top, face)
            assert drawn_top == top
    # Each edge can be reached with both orientations. Check all 18
    # moves on each of the 24 directed edges, independently of the example.
    for move, (_, _, perm, flips) in M.items():
        for i, e in enumerate(E):
            old = E[perm[i]]
            for bit in (0, 1):
                v = np.array(reference[tuple(loc(old))]) * (-1)**bit
                if move[0] in old:
                    for _ in range(quarter_turns[move[1:]]):
                        v = rotate(v, move[0])
                assert np.dot(v, reference[tuple(loc(e))]) == 1 - 2*(bit ^ flips[i])


def draw_arrows(add, arrows, fs, projection, origin):
    """At a silhouette the same physical edge is visible from both sides."""
    for p, v in arrows.items():
        if not any(f in fs for f in E[edge_at[p]]):
            continue
        x, y = projection @ (1.5*np.array(p)) + origin
        dx, dy = projection @ v
        angle = np.degrees(np.arctan2(dy, dx))
        fill = ink if v == reference[p] else red
        add(f'<path transform="translate({x} {y}) rotate({angle})" '
            'd="M-44 -6 H9 V-18 L46 0 9 18 V6 H-44 Z" '
            f'fill="{fill}" stroke="white" stroke-width="4" stroke-linejoin="round"/>')


def render(name, title, word, mode=''):
    state, st, arrows = fields(word)
    angles = symbol_angles(st)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1860" viewBox="0 0 1600 1860"><rect width="1600" height="1860" fill="#eef3f6"/>']
    add = out.append

    def text(x, y, t, size, c=ink):
        add(f'<text x="{x}" y="{y}" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="{size}" fill="{c}">{t}</text>')

    text(800, 72, title, 46)
    for col in range(2):
        x = 410 + col*780
        text(x, 138, ['Цвета', 'Метки и ориентация рёбер'][col], 32, '#16685f')
        for row, fs in enumerate(['UFR', 'DBL']):
            y = 571 + 825*row
            add(f'<rect x="{x-378}" y="{y-403}" width="756" height="806" rx="32" fill="#fff"/>')
            sign = 1 - 2*row
            P = np.array([[sign, 0, -sign], [1/np.sqrt(3), -2/np.sqrt(3), 1/np.sqrt(3)]])*104
            origin = [x, y-14]
            for f in fs:
                n = N[f]
                u = up[f]
                r = np.cross(u, n)
                a, b = P @ r
                c, d = P @ (-u)
                X, Y = P @ (1.5*n) + origin
                add(f'<g transform="matrix({a/100} {b/100} {c/100} {d/100} {X} {Y})"><rect x="-150" y="-150" width="300" height="300" stroke="{ink}" stroke-width="2" fill="{ink}"/>')
                for i in [-1, 0, 1]:
                    for j in [-1, 0, 1]:
                        p = n + i*r - j*u
                        v = st[tuple(p), tuple(n)]
                        fill = marks.get(v, '#ffffff') if col else colors[v]
                        add(f'<g transform="translate({100*i} {100*j})"><rect x="-47" y="-47" width="94" height="94" rx="9" fill="{fill}"/>')
                        if col and v in symbols:
                            angle = angles[tuple(p), tuple(n)]
                            add(f'<g transform="rotate({angle})">')
                            symbol = symbols[v]
                            if symbol in ('+', '−'):
                                # Centre both signs exactly on the sticker's rotation axis.
                                path = 'M-25 0 H25' + (' M0 -25 V25' if symbol == '+' else '')
                                add(f'<path d="{path}" stroke="{ink}" stroke-width="10"/>')
                            else:
                                text(0, 20, symbol, 55)
                            add('</g>')
                        # Keep the seam and the face markings unobstructed.
                        if not col:
                            if mode == 'bad' and abs(p).sum() == 2 and state[3][edge_at[tuple(p)]]:
                                text(0, 17, '×', 58)
                            if mode == 'edges' and abs(p).sum() == 2:
                                text(0, 18, edge_family(p), 50)
                            if mode == 'corners' and abs(p).sum() == 3:
                                text(0, 18, 'A' if np.prod(p) == 1 else 'B', 50)
                        add('</g>')
                add('</g>')
            if col:
                draw_arrows(add, arrows, fs, P, origin)
            text(x, y+385, ['Сверху U  ·  слева F  ·  справа R', 'Снизу D  ·  слева B  ·  справа L'][row], 27)
    for x, f in [(90, 'U'), (230, 'D')]:
        add(f'<rect x="{x}" y="1806" width="38" height="30" rx="5" fill="{marks[f]}"/>')
        text(x+65, 1832, f, 30)
    text(580, 1832, '+ = F    − = B    L    R', 30)
    text(1020, 1832, '➜  бит 0', 31)
    text(1360, 1832, '➜  бит 1', 31, red)
    add('</svg>')
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp)/(name+'.svg')
        src.write_text(''.join(out), encoding='utf-8')
        subprocess.run(['inkscape', str(src), '-o', str(ROOT/'img'/(name+'.png'))], check=True)


if __name__ == '__main__':
    check()
    (ROOT/'img').mkdir(exist_ok=True)
    render('F', 'Один поворот F', ['F'])
    render('bad', 'Перевёрнутые рёбра', example, 'bad')
    render('edges', 'Три семейства рёбер', [], 'edges')
    render('corners', 'Две угловые тетрады', [], 'corners')
    word = example[:]
    render('0', 'Начальная позиция', word)
    titles = ['01   /   Рёбра ориентированы', '02   /   Углы и экватор',
              '03   /   Достаточно полуоборотов', '04   /   Кубик собран']
    for i, (path, s) in enumerate(solve(example), 1):
        word += path
        render(str(i), titles[i-1], word)
