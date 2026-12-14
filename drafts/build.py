"""Rebuild only the experimental A5 reader. Run with python3 drafts/build.py."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from html import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import render_3d as cube

NAVY, SEA, RUST = '#142d43', '#00695e', '#b3322d'
IMAGES = HERE / 'img'
W, H, L = 148*mm, 210*mm, 31
A = W-2*L
PARTS = [('А', 'together', 'Кубик · совместное исследование'),
         ('Б', 'journal', 'Кубик · журнальная задача'),
         ('В', 'visual', 'Кубик · геометрия движения'),
         ('Г', 'detour', 'Кубик и бумага · совместное исследование'),
         ('', 'discovery', 'Общая концовка')]


def plate(name, steps):
    """Looking straight at B from outside, clockwise is positive in SVG."""
    width = max(540, 230*len(steps))
    paper = name in ('paper', 'guess')
    height = 306 if paper else 266
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width*2}" height="{height*2}" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" rx="16" fill="#eef5f5"/>']
    for index, count in enumerate(steps):
        x = width*(index+.5)/len(steps)
        y = 143 if paper else 113
        if paper:
            out.append(f'<g transform="translate({x} 23)"><path fill="#dc922b" d="M-78 -7H55V7H-78Z"/>'
                       f'<path fill="{NAVY}" d="M55 -7L79 0 55 7Z"/></g>')
        out.append(f'<g transform="translate({x} {y}) rotate({90*count})">')
        if paper:
            out.append(f'<rect x="-90" y="-90" width="180" height="180" fill="white" stroke="{NAVY}" stroke-width="3"/>')
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                mid = i == j == 0
                out.append(f'<g transform="translate({60*i} {60*j})">')
                fill = '#d1eae6' if mid and not paper else 'white'
                out.append(f'<rect x="-30" y="-30" width="60" height="60" rx="{0 if paper else 5}" fill="{fill}" stroke="{NAVY}" stroke-width="{1 if paper else 3}"/>')
                if not mid or not paper:
                    rotation = -90*count if mid else 0
                    out.append(f'<path d="M-16 0 H16" stroke="{NAVY}" stroke-width="6" transform="rotate({rotation})"/>')
                if name == 'orbit' and i == 0 and j == -1:
                    out.append(f'<circle r="10" stroke="white" stroke-width="2" fill="{RUST}"/>')
                out.append('</g>')
        if paper:
            out.append(f'<path d="M-14 -93L0 -75 14 -93" fill="#eef5f5" stroke="{RUST}" stroke-width="4"/>')
        label = ['Начало', '1 шаг', '2 шага', '3 шага', '4 шага'][count]
        out.append(f'</g><text x="{x}" y="{height-18}" text-anchor="middle" font-family="DejaVu Sans" font-size="24" font-weight="bold" fill="{SEA}">{label}</text>')
    out.append('</svg>')
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp)/'panel.svg'
        src.write_text(''.join(out), encoding='utf-8')
        subprocess.run(['inkscape', str(src), '-o', str(IMAGES/(name+'.png'))], check=True)


def figures():
    IMAGES.mkdir(exist_ok=True)
    for name, count in [('start', 1), ('even', 3), ('orbit', 5), ('guess', 2), ('paper', 5)]:
        plate(name, range(count))
    # Redirect the standard pair of 3D views to the draft directory only.
    old = cube.ROOT
    try:
        cube.ROOT = HERE
        cube.render('half', 'Два четвертьоборота B', ['B2'])
    finally:
        cube.ROOT = old


def paragraph(text, size, bold=False, color=NAVY):
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', escape(text))
    return Paragraph(text, ParagraphStyle('p', fontName='DB' if bold else 'D',
                     fontSize=size, leading=size*1.36, textColor=HexColor(color)))


def page_items(body, size):
    items = []
    for block in body.strip().split('\n\n'):
        if block.startswith('[Продолжение'):
            continue
        if block.startswith('!['):
            path = HERE / re.search(r'\((.+)\)$', block)[1]
            image = ImageReader(str(path))
            w, h = image.getSize()
            k = min(A/w, (345 if path.stem == 'half' else 130)/h)
            items.append((image, w*k, h*k))
            continue
        if block.startswith('|'):
            rows = [line.strip('|').split('|') for line in block.splitlines()]
            del rows[1]
            widths = [A/5]*5 if len(rows[0]) == 5 else [.185*A, .34*A, .475*A]
            obj = Table([[paragraph(v.strip(), min(size-1, 9.3), i == 0, NAVY if i else '#ffffff')
                          for v in row] for i, row in enumerate(rows)], colWidths=widths)
            obj.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), HexColor(SEA)),
                                     ('ROWBACKGROUNDS', (0,1), (-1,-1), [HexColor('#ebf4f3'), HexColor('#f6f7f8')]),
                                     ('VALIGN', (0,0), (-1,-1), 'MIDDLE')]))
        else:
            obj = paragraph(block, size, color=SEA if block.startswith('**') else NAVY)
        items.append((obj, A, obj.wrap(A,H)[1]))
    return items


def build():
    fonts = Path(os.getenv('DEJAVU_DIR','/usr/share/fonts/truetype/dejavu'))
    for key, suffix in [('D',''),('DB','-Bold')]:
        pdfmetrics.registerFont(TTFont(key, str(fonts/('DejaVuSans'+suffix+'.ttf'))))
    pdfmetrics.registerFontFamily('D', normal='D', bold='DB')
    c = Canvas(str(HERE/'first-chapter.pdf'), pagesize=(W,H))
    c.bookmarkPage('1')
    c.setTitle('Сколько раз повернули кубик? Четыре начала одной главы')
    c.setAuthor('Rubik-Subgroups')

    def label(x, y, value, size=10, color=NAVY, face='DB'):
        c.setFont(face, size)
        c.setFillColor(HexColor(color))
        c.drawString(x,y,value)

    pages = []
    contents = []
    for letter, name, style in PARTS:
        md = (HERE/(name+'.md')).read_text(encoding='utf-8')
        title = md.splitlines()[0][2:]
        start = len(pages)+2
        for part in md.split('\n## ')[1:]:
            heading, body = part.split('\n',1)
            pages.append((letter,style,heading,body))
        contents.append((letter, title, style, start, len(pages)+1))
    ending = contents[-1][3]
    assert len({end-start for *_,start,end in contents[:-1]}) == 1
    c.setFillColor(HexColor(NAVY))
    c.rect(0,H-139,W,139,fill=1,stroke=0)
    label(L,H-37,'КУБИК РУБИКА     /     ПРОБНАЯ ГЛАВА',10,'#9be7d4')
    label(L,H-80,'Сколько раз повернули',24,'#ffffff')
    label(L,H-111,'кубик?',24,'#ffffff')
    p = paragraph(f'Выбери одно из четырёх начал. Затем перейди на страницу {ending}. Там все четыре пути сходятся.', 12)
    p.wrap(A,H)
    p.drawOn(c,L,H-203)
    for i,(letter,title,style,start,end) in enumerate(contents):
        y = H-246-i*61
        label(L,y,letter,15,SEA)
        label(L+23,y,title,12)
        label(L+23,y-17,style,9,SEA,'D')
        label(W-67,y,f'{start}–{end}',10)
        c.linkRect('',str(start),(L,y-23,W-L,y+16),thickness=0)
    label(L,35,'Для сравнения путей выбери А и Г, для сравнения стиля — А, Б и В.',9,NAVY,'D')
    c.showPage()
    for no,(letter,style,heading,body) in enumerate(pages,2):
        c.bookmarkPage(str(no))
        if no in [row[3] for row in contents]:
            c.addOutlineEntry((letter+'  '+style).strip(),str(no))
        label(L,H-31,(letter+'   /   '+style if letter else style),9,SEA)
        label(L,H-66,heading,min(18,A/pdfmetrics.stringWidth(heading,'DB',1)))
        y = H-82
        for step in range(120,89,-1):
            items = page_items(body,step/10)
            if sum(h+8 for _,_,h in items) <= y-34:
                break
        else:
            raise ValueError(f'Текст не помещается на странице {no}')
        for obj,w,h in items:
            y -= h
            if isinstance(obj,ImageReader):
                c.drawImage(obj,(W-w)/2,y,w,h)
            else:
                obj.drawOn(c,L,y)
            y -= 8
        print(no, step/10, round(y), heading)
        label(W-L-14,18,str(no),10,SEA)
        if letter and no in [row[4] for row in contents]:
            label(L,19,f'Продолжение на странице {ending}   →',9,SEA)
            c.linkRect('',str(ending),(L,12,240,34),thickness=0)
        else:
            label(L,19,'К выбору начала',9,SEA)
            c.linkRect('','1',(L,12,180,34),thickness=0)
        c.showPage()
    c.save()


if __name__ == '__main__':
    figures()
    build()
