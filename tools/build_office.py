# -*- coding: utf-8 -*-
"""把 Markdown 素材渲染为 Word / PPTX。全部虚构数据。"""
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pptx import Presentation
from pptx.util import Inches as PInches, Pt as PPt

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs'


def add_md_to_docx(md_path, docx_path, with_images=True):
    text = Path(md_path).read_text(encoding='utf-8')
    lines = text.splitlines()
    doc = Document()
    style = doc.styles['Normal']
    style.font.name = 'Microsoft YaHei'
    style.font.size = Pt(10.5)
    i = 0
    n = len(lines)
    while i < n:
        raw = lines[i]
        line = raw.rstrip()
        if not line.strip():
            i += 1
            continue
        if line.startswith('!['):
            if with_images:
                m = re.search(r'\((.*?)\)', line)
                if m:
                    img = DOCS / m.group(1)
                    if img.exists():
                        doc.add_picture(str(img), width=Inches(6.0))
                        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            i += 1
            continue
        if line.startswith('#'):
            level = len(line) - len(line.lstrip('#'))
            title = line[level:].strip()
            h = doc.add_heading(title, level=min(level, 4))
            i += 1
            continue
        if line.startswith('|'):
            block = []
            while i < n and lines[i].strip().startswith('|'):
                block.append(lines[i].strip())
                i += 1
            rows = [r for r in block if not re.match(r'^\|[\s\-:|]+\|?$', r)]
            cells = [[c.strip() for c in r.strip('|').split('|')] for r in rows]
            if cells:
                cols = max(len(r) for r in cells)
                table = doc.add_table(rows=len(cells), cols=cols)
                table.style = 'Table Grid'
                for ri, row in enumerate(cells):
                    for ci in range(cols):
                        val = row[ci] if ci < len(row) else ''
                        cell = table.cell(ri, ci)
                        cell.text = val
            continue
        if line.startswith('>'):
            p = doc.add_paragraph(line.lstrip('>').strip())
            p.runs[0].italic = True if p.runs else False
            i += 1
            continue
        if re.match(r'^\d+\.\s', line) or line.startswith('- '):
            p = doc.add_paragraph(line, style='List Bullet')
            i += 1
            continue
        p = doc.add_paragraph(line)
        i += 1
    doc.save(docx_path)
    return docx_path


def build_course_pptx(md_path, pptx_path):
    text = Path(md_path).read_text(encoding='utf-8')
    chunks = re.split(r'^## ', text, flags=re.M)
    pages = []
    for ch in chunks[1:]:
        lines = ch.splitlines()
        head = lines[0].strip()
        body = [l.strip() for l in lines[1:] if l.strip()]
        pages.append((head, body))
    prs = Presentation()
    prs.slide_width = PInches(13.333)
    prs.slide_height = PInches(7.5)
    blank = prs.slide_layouts[6]
    for idx, (head, body) in enumerate(pages):
        slide = prs.slides.add_slide(blank)
        # header bar
        tb = slide.shapes.add_textbox(PInches(0.5), PInches(0.3), PInches(12.3), PInches(1.0))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = head
        r.font.size = PPt(30)
        r.font.bold = True
        r.font.name = 'Microsoft YaHei'
        content = slide.shapes.add_textbox(PInches(0.6), PInches(1.5), PInches(12.1), PInches(5.4))
        ctf = content.text_frame
        ctf.word_wrap = True
        if not body:
            body = [head]
        for j, bl in enumerate(body):
            para = ctf.paragraphs[0] if j == 0 else ctf.add_paragraph()
            run = para.add_run()
            run.text = bl
            run.font.size = PPt(20)
            run.font.name = 'Microsoft YaHei'
            para.space_after = PPt(8)
        # footer page number
        fb = slide.shapes.add_textbox(PInches(11.9), PInches(6.9), PInches(1.2), PInches(0.4))
        fr = fb.text_frame.paragraphs[0].add_run()
        fr.text = '%d / %d' % (idx + 1, len(pages))
        fr.font.size = PPt(12)
        fr.font.name = 'Microsoft YaHei'
    prs.save(pptx_path)
    return pptx_path


def build_all():
    pairs = [
        ('操作手册.md', '操作手册.docx', True),
        ('主管审批检查清单.md', '主管审批检查清单.docx', False),
        ('考核题与答案.md', '考核题与答案.docx', False),
    ]
    produced = []
    for mdf, docxf, wi in pairs:
        p = add_md_to_docx(DOCS / mdf, DOCS / docxf, with_images=wi)
        produced.append(p)
        print('docx', p.name, p.stat().st_size, 'bytes')
    ppt = build_course_pptx(DOCS / '培训课件.md', DOCS / '培训课件.pptx')
    produced.append(ppt)
    print('pptx', ppt.name, ppt.stat().st_size, 'bytes')
    return produced


if __name__ == '__main__':
    build_all()
