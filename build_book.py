"""Build the A5 edition and a reflowable EPUB 3 from book.md."""
import posixpath
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_STORED

from book_source import BODY, EPUB, PDF, ROOT, TITLE


def check_epub(path):
    """Check packaging, internal links and chapter contents before publishing."""
    with ZipFile(path) as book:
        first = book.infolist()[0]
        if (first.filename != 'mimetype' or first.compress_type != ZIP_STORED or
                book.read(first) != b'application/epub+zip' or book.testzip()):
            raise ValueError('Повреждён контейнер EPUB')
        files = set(book.namelist())
        xml = {p: ET.fromstring(book.read(p)) for p in files
               if p.endswith(('.xml', '.opf', '.ncx', '.xhtml'))}
        for name, root in xml.items():
            for node in root.iter():
                for attr, value in node.attrib.items():
                    if attr.split('}')[-1] not in ('href', 'src'):
                        continue
                    url = urlsplit(value)
                    if url.scheme:
                        continue
                    target = posixpath.normpath(posixpath.join(
                        posixpath.dirname(name), unquote(url.path))) if url.path else name
                    if target not in files:
                        raise ValueError(f'{name} → {target}')
                    if url.fragment and not any(el.get('id') == unquote(url.fragment)
                                                for el in xml[target].iter()):
                        raise ValueError(f'{name} → {value}')
        package = xml['META-INF/container.xml'].find('.//{*}rootfile').get('full-path')
        opf = xml[package]
        items = {el.get('id'): posixpath.join(posixpath.dirname(package), el.get('href'))
                 for el in opf.findall('.//{*}item')}
        spine = [items[el.get('idref')] for el in opf.findall('.//{*}itemref')]
        chapters = [xml[p] for p in spine if xml[p].find('.//{*}section') is not None]

        def elements(tag):
            return [el for ch in chapters for el in ch.iterfind('.//{*}'+tag)]
        if len(elements('table')) != len(re.findall(r'^\|[-:| ]+\|$', BODY, re.M)):
            raise ValueError('В EPUB изменилось число таблиц')
        headings = [''.join(el.itertext()) for el in elements('h1')]
        if headings != re.findall(r'^## (.+)$', BODY, re.M):
            raise ValueError('Нарушена последовательность глав EPUB')
        code = [''.join(el.itertext()) for el in elements('pre')]
        if code != re.findall(r'^```[^\n]*\n(.*?)\n```', BODY, re.M | re.S):
            raise ValueError('В EPUB изменились строки с ходами или программным кодом')
        images = re.findall(r'!\[.*?\]\((img/[^)]+)\)', BODY)
        embedded = [book.read(posixpath.normpath(posixpath.join(posixpath.dirname(p),
                                                                 el.get('src'))))
                    for p in spine for el in xml[p].iterfind('.//{*}img')]
        if embedded != [(ROOT / p).read_bytes() for p in images]:
            raise ValueError('В EPUB изменились рисунки или их порядок')
        print(f'EPUB проверен. Разделов {len(headings)}, рисунков {len(images)}, блоков кода {len(code)}.')


def build():
    subprocess.run([sys.executable, 'build_pdf.py'], cwd=ROOT, check=True)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        dest = Path(temp) / EPUB.name
        cover = Path(temp) / 'cover'
        subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-singlefile',
                        '-scale-to', '1800', '-png', str(PDF), str(cover)], check=True)
        subprocess.run([
            'pandoc', '--from=gfm', '--to=epub3', '--shift-heading-level-by=-1',
            '--toc', '--toc-depth=2', '--metadata=toc-title:Содержание',
            '--metadata=lang:ru', '--metadata=title:' + TITLE,
            '--metadata=author:Rubik-Subgroups',
            '--metadata=identifier:https://github.com/l3chat/Rubik-Subgroups',
            '--epub-cover-image=' + str(cover.with_suffix('.png')),
            '--epub-title-page=false', '--no-highlight', '--css=epub.css',
            '--output', str(dest)
        ], input=BODY.encode('utf-8'), cwd=ROOT, check=True)
        check_epub(dest)
        dest.replace(EPUB)


if __name__ == '__main__':
    build()
