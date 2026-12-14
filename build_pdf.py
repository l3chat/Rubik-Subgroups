"""Generate the Russian A5 edition from the Markdown sections."""
import os,re,html
from pathlib import Path
from book_source import TITLE, PAGES, PDF
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor as col
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph,Table,TableStyle
os.chdir(Path(__file__).resolve().parent)
for key,suf in [('D',''),('DB','-Bold'),('M','Mono')]:
    fm.registerFont(TTFont(key,str(Path(os.getenv('DEJAVU_DIR','/usr/share/fonts/truetype/dejavu'))/('DejaVuSans'+suf+'.ttf'))))
fm.registerFontFamily('D',normal='D',bold='DB')
W,H=148*mm,210*mm
L=33; A=W-2*L
navy='#142d43'; green='#00695e'; sea='#dbf0eb'; gray='#506779'
c=Canvas(str(PDF),pagesize=(W,H))
c.setTitle(TITLE)
c.setAuthor('Rubik-Subgroups')
def box(x,y,w,h,color):
    c.setFillColor(col(color));c.rect(x,y,w,h,fill=1,stroke=0)
def txt(x,y,s,size=10,color=navy,font='DB'):
    c.setFillColor(col(color));c.setFont(font,size);c.drawString(x,y,s)
def frame(i,title):
    c.bookmarkPage(str(i));c.addOutlineEntry(title,str(i))
    txt(L,H-27,'КУБИК РУБИКА',8,green)
    txt(L+91,H-27,title,8,gray,'D')
    box(L,H-36,A,.65,'#afc9c6')
    txt(L,19,'СПУСК ПО ПОДГРУППАМ',7,gray)
    txt(W-L-14,18,str(i).zfill(2),10,green)
def para(s,z,style='D',color=navy):
    s=html.escape(s,quote=False)
    s=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'`(.*?)`',r'<font color="#00695e"><b>\1</b></font>',s)
    s=re.sub(r'\[(.*?)\]\((.*?)\)',r'<link href="\2" color="#00695e"><b>\1</b></link>',s)
    return Paragraph(s,ParagraphStyle('p',fontName=style,fontSize=z,leading=z*1.35,textColor=col(color)))
box(0,0,W,H,navy)
txt(L,546,'МАТЕМАТИЧЕСКИЙ ПРАКТИКУМ     /     3 × 3 × 3',10,'#93ecda')
name, subtitle = TITLE.split('. ', 1)
txt(L,480,name.replace(' 3×3×3', ''),38,'#ffffff')
txt(L,445,subtitle,23,'#ffffff','D')
c.saveState()
path=c.beginPath();path.rect(0,180,W,215);c.clipPath(path,stroke=0)
c.drawImage('img/0.png',0,395-(1860-158)*W/1600,W,1860*W/1600)
c.restoreState()
txt(L,126,'Алгоритм Тистлетуэйта',19,'#ffffff')
txt(L,92,'G₀   ⊃   G₁   ⊃   G₂   ⊃   G₃   ⊃   {e}',17,'#93ecda','D')
txt(L,40,'Четыре этапа сборки с примерами на Python',11,'#ffffff','D')
c.showPage()
frame(2,'Содержание')
txt(L,508,'Содержание',23)
toc = [(i, heading) for i, (_, body) in enumerate(PAGES, 3)
       for heading in re.findall(r'^## (.+)$', body, re.M)]
for j, (n, title) in enumerate(toc):
    y = 468 - min(34, 310 / max(1, len(toc)-1)) * j
    size = min(12, (A-30) / fm.stringWidth(title, 'D', 1))
    txt(L, y, title, size, navy, 'D')
    txt(W-L-17, y, str(n).zfill(2), 11, green)
    box(L,y-10,A,.5,'#c6d9d9');c.linkRect('',str(n),(L,y-9,W-L,y+15),relative=0,thickness=0)
example_page = next(n for n, title in toc if title.startswith("2. "))
moves_page = next(i for i, (_, body) in enumerate(PAGES, 3) if 'G1 (' in body)
q=para(f'Чтобы повторить сборку с кубиком в руках, начни со страницы {example_page}. Последовательности ходов всех четырёх этапов собраны на странице {moves_page}.',11)
q.wrap(A,500);q.drawOn(c,L,60);c.showPage()
def typeset(body,z,draw=False):
    y=H-49
    blocks=body.strip().split('\n\n')
    images=sum(b.startswith('![') for b in blocks)
    for b in blocks:
        if b.startswith('!['):continue
        if b.startswith('```'):
            ls=b.splitlines()[1:-1]
            fs=min(z, (A-18)/max(fm.stringWidth(l,'M',1) for l in ls))
            h=fs*1.36*len(ls)+13
            if draw:
                box(L,y-h,A,h,sea)
                for k,l in enumerate(ls):txt(L+9,y-7-fs-k*fs*1.36,l,fs,green,'M')
            y-=h+9
        elif b.startswith('|'):
            rows=[list(map(str.strip,l.strip('|').split('|'))) for l in b.splitlines()]
            del rows[1]
            ratios={'Грань':[.36,.32,.32],'Группа':[.16,.41,.43],'После хода':[.28,.72],'Этап':[.13,.37,.22,.28],'Запрос':[.2,.8]}[rows[0][0]]
            tab=Table([[para(s,min(z-1,9.3),'D' if k else 'DB',navy if k else '#ffffff') for s in row] for k,row in enumerate(rows)],colWidths=[A*r for r in ratios])
            tab.setStyle(TableStyle([('ROWBACKGROUNDS',(0,1),(-1,-1),[col('#e8f4f1'),col('#f4f7f8')]),('BACKGROUND',(0,0),(-1,0),col(green)),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),3)]))
            h=tab.wrap(A,H)[1]
            if draw:tab.drawOn(c,L,y-h)
            y-=h+9
        else:
            for l in b.splitlines():
                if l.startswith('## '):p=para(l[3:],z*1.56,'DB')
                elif l.startswith('### '):p=para(l[4:],z*1.26,'DB',green)
                else:p=para(re.sub('^- ','•  ',l),z)
                h=p.wrap(A,H)[1]
                if draw:p.drawOn(c,L,y-h)
                y-=h+z*.74
    room=y-31
    if images and draw:
        h=min(room,A*1860/1600);w=h*1600/1860
        c.drawImage(re.search(r'!\[.*?\]\((.*?)\)',body).group(1),(W-w)/2,y-h,w,h)
    return room
for i,(title,body) in enumerate(PAGES,3):
    frame(i,title)
    z=11.2
    while typeset(body,z)<(317 if '![' in body else 0) and z>8.3:z-=.1
    room=typeset(body,z,True)
    print(i,round(z,1),int(room),title)
    if room <= 0 or ('![' in body and room < 317):
        raise ValueError(f'На странице {i} не хватает места для текста или рисунка')
    c.showPage()
c.save()
