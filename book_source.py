"""One Markdown manuscript, with invisible print pagination."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PDF = ROOT / 'Rubik-Subgroups-A5.pdf'
EPUB = ROOT / 'Rubik-Subgroups.epub'
source = (ROOT / 'book.md').read_text(encoding='utf-8')
header, _, manuscript = source.partition('\n')
if not header.startswith('# '):
    raise ValueError('Первая строка book.md должна содержать заголовок книги')
TITLE = header[2:].strip()
parts = re.split(r'^<!-- A5 \| (.+?) -->$', manuscript, flags=re.M)
if parts[0].strip() or len(parts) < 3:
    raise ValueError('Перед первым разделом нужна метка <!-- A5 | Название -->')
PAGES = list(zip(parts[1::2], parts[2::2]))
if any(body.count('![') > 1 for _, body in PAGES):
    raise ValueError('Для каждого рисунка нужна отдельная страница A5')
BODY = '\n\n'.join(body.strip() for _, body in PAGES)
