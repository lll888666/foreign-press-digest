#!/usr/bin/env python3
"""外刊精读册生成器：读取 JSON 稿件 -> 输出 docx

用法：
    python3 build_digest.py digest.json 输出.docx

JSON 结构见 references/output-spec.md
"""
import json
import re
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

BLUE = RGBColor(0x1F, 0x2A, 0xD8)
BROWN = RGBColor(0x8A, 0x6D, 0x3B)
GRAY = RGBColor(0x77, 0x77, 0x77)
TOK = re.compile(r'\*\*(.+?)\*\*')


def add_rich(p, text, size=11):
    """渲染 **加粗** 片段；其余照常"""
    pos = 0
    for m in TOK.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()]); r.font.size = Pt(size)
        r = p.add_run(m.group(1))
        r.font.size = Pt(size); r.bold = True; r.font.color.rgb = BLUE
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:]); r.font.size = Pt(size)


def label(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text); r.bold = True
    r.font.size = Pt(10.5); r.font.color.rgb = BROWN


def build(spec, out_path):
    doc = Document()
    st = doc.styles['Normal']
    st.font.name = 'Times New Roman'
    st.font.size = Pt(11)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(spec.get('title', '外刊精读 · 精选合集'))
    r.bold = True; r.font.size = Pt(20)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(spec.get('subtitle', '共 %d 篇 · 原文（重点表达加粗）＋参考译文＋高分表达积累' % len(spec['articles'])))
    r.font.size = Pt(10.5); r.font.color.rgb = GRAY

    note = spec.get('note', '节选自公开外刊，仅供语言学习；译文由 AI 生成，供参考')
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(note); r.font.size = Pt(9); r.font.color.rgb = GRAY

    for a in spec['articles']:
        h = doc.add_heading(level=2)
        r = h.add_run('%s · %s' % (a['no'], a.get('zh') or a['title']))
        r.font.size = Pt(14); r.bold = True; r.font.color.rgb = RGBColor(0, 0, 0)

        p = doc.add_paragraph()
        r = p.add_run(a['title'])
        r.font.size = Pt(10.5); r.italic = True; r.font.color.rgb = GRAY

        meta = '｜'.join(x for x in [a.get('src'), a.get('author'), a.get('date')] if x)
        p = doc.add_paragraph()
        r = p.add_run(meta); r.font.size = Pt(9); r.font.color.rgb = GRAY
        if a.get('url'):
            p = doc.add_paragraph()
            r = p.add_run(a['url']); r.font.size = Pt(8); r.font.color.rgb = GRAY

        label(doc, '【原文】')
        for t in a['paras']:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = 1.4
            add_rich(p, t, 11)

        label(doc, '【参考译文】')
        for t in a['trans']:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = 1.4
            add_rich(p, t, 10.5)

        label(doc, '【高分表达积累】')
        for ph in a['phrases']:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(ph['ph']); r.bold = True
            r.font.size = Pt(11); r.font.color.rgb = BLUE
            r = p.add_run('　' + ph['zh']); r.font.size = Pt(10.5)
            for en, zh in ph.get('ex', []):
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.left_indent = Pt(12)
                r = p.add_run(en); r.font.size = Pt(10)
                p2 = doc.add_paragraph()
                p2.paragraph_format.left_indent = Pt(12)
                p2.paragraph_format.space_after = Pt(4)
                r = p2.add_run(zh); r.font.size = Pt(10); r.font.color.rgb = GRAY

    doc.save(out_path)
    return out_path


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    out = build(spec, sys.argv[2])
    print('saved', out, '| 篇数', len(spec['articles']))


if __name__ == '__main__':
    main()
