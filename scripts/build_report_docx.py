# -*- coding: utf-8 -*-
"""把 实验2-实验报告.md 转成 DOCX，基于模板复制件排版。"""
import re
import shutil
from pathlib import Path

from PIL import Image
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BT = chr(96)          # 反引号，避免源码里出现字面反引号
TEMPLATE = "《计算机系统基础》实验报告模版.docx"
OUT = "实验2-实验报告.docx"
MD = "实验2-实验报告.md"

MAX_IMG_W = 14.4
MAX_IMG_H = 13.0
CODE_TOKEN = BT + "[^" + BT + "]+" + BT
INLINE_RE = r"(\*\*.+?\*\*|" + CODE_TOKEN + r")"


def set_run_font(run, latin="Times New Roman", ea="宋体", size=None, bold=None, color=None):
    run.font.name = latin
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), latin)
    rfonts.set(qn("w:hAnsi"), latin)
    rfonts.set(qn("w:eastAsia"), ea)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def norm_text(s):
    """压缩无用空格：连续空格合一、中文标点前后去空格、行首尾去空格。"""
    s = s.replace("　", " ")
    s = re.sub(r"[ \t]{2,}", " ", s)
    s = re.sub(r"\s+(?=[，。；：、？！）】》」』”’])", "", s)
    s = re.sub(r"(?<=[（【《「『“‘])\s+", "", s)
    # 中文相邻的空格一律去掉，只保留西文之间的空格（如 IEEE 754、gcc -g）
    cjk = "\u4e00-\u9fff\u3000-\u303f\uff00-\uffef"
    s = re.sub(r"(?<=[" + cjk + r"]) ", "", s)
    s = re.sub(r" (?=[" + cjk + r"])", "", s)
    # 破折号后补一个空格，避免与后文粘连
    s = re.sub(r"——\s*", "—— ", s)
    return s.strip()


def with_marker(text):
    """保留行首编号（1. / 2.1 / 3.3.1）后的一个空格，其余部分压缩空格。"""
    m = re.match(r"^(\d+(?:\.\d+)*\.?)\s+(.*)$", text.strip())
    if m:
        return m.group(1) + " " + norm_text(m.group(2))
    return norm_text(text)


def norm_code(line):
    """保留行首缩进，行内连续空格压缩为一个。"""
    lead = re.match(r"^\s*", line).group(0)
    body = re.sub(r"[ \t]{2,}", " ", line[len(lead):])
    return lead + body


def shade(paragraph, fill="F4F4F4"):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    paragraph._p.get_or_add_pPr().append(shd)


def no_space(paragraph, before=0, after=0, line=None):
    pf = paragraph.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if line is not None:
        pf.line_spacing = line


def add_inline(paragraph, text, size=12, latin="Times New Roman", ea="宋体", bold_all=False):
    for tok in re.split(INLINE_RE, text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            inner = tok[2:-2]
            for sub in re.split("(" + CODE_TOKEN + ")", inner):
                if not sub:
                    continue
                if len(sub) > 2 and sub.startswith(BT) and sub.endswith(BT):
                    r = paragraph.add_run(sub[1:-1])
                    set_run_font(r, "Consolas", "宋体", size - 0.5, True)
                    r.font.color.rgb = RGBColor(0xA6, 0x1B, 0x2B)
                else:
                    r = paragraph.add_run(sub)
                    set_run_font(r, latin, "黑体", size, True)
        elif len(tok) > 2 and tok.startswith(BT) and tok.endswith(BT):
            r = paragraph.add_run(tok[1:-1])
            set_run_font(r, "Consolas", "宋体", size - 0.5, bold_all)
            r.font.color.rgb = RGBColor(0xA6, 0x1B, 0x2B)
        else:
            r = paragraph.add_run(tok)
            set_run_font(r, latin, ea, size, bold_all)


def main():
    shutil.copyfile(TEMPLATE, OUT)
    doc = Document(OUT)

    body = doc.element.body
    for child in list(body):
        if child.tag == qn("w:sectPr"):
            continue
        body.remove(child)

    normal = doc.styles["Normal"]
    normal.font.size = Pt(12)
    normal.font.name = "Times New Roman"
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), "宋体")

    def title(text):
        p = doc.add_paragraph(style="Heading 2")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        no_space(p, 0, 18)
        r = p.add_run(norm_text(text))
        set_run_font(r, "Times New Roman", "黑体", 22, True)

    def heading(text, level):
        sizes = {1: 14, 2: 13, 3: 12}
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.keep_with_next = True
        no_space(p, 12 if level == 1 else 8, 6, 1.35)
        r = p.add_run(with_marker(text))
        set_run_font(r, "Times New Roman", "黑体", sizes[level], True)

    def para(text, indent=True, size=12):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.first_line_indent = Pt(size * 2) if indent else Pt(0)
        no_space(p, 0, 4, 1.5)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_inline(p, norm_text(text), size)
        return p

    def numbered(text):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Pt(24)
        pf.first_line_indent = Pt(-12)
        no_space(p, 0, 3, 1.5)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_inline(p, with_marker(text), 12)

    def bullet(text):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Pt(24)
        pf.first_line_indent = Pt(-12)
        no_space(p, 0, 3, 1.5)
        add_inline(p, norm_text(text), 12)

    def code_block(lines):
        for idx, raw in enumerate(lines):
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.first_line_indent = Pt(0)
            pf.left_indent = Pt(12)
            no_space(p, 6 if idx == 0 else 0, 6 if idx == len(lines) - 1 else 0, 1.0)
            shade(p)
            r = p.add_run(norm_code(raw) if raw else " ")
            set_run_font(r, "Consolas", "宋体", 8.5)

    def table(rows, weights=None):
        def split_row(row):
            txt = row.strip()
            if txt.startswith("|"):
                txt = txt[1:]
            if txt.endswith("|") and not txt.endswith("\\|"):
                txt = txt[:-1]
            parts, buf, in_code = [], [], False
            k = 0
            while k < len(txt):
                ch = txt[k]
                if ch == "\\" and k + 1 < len(txt) and txt[k + 1] == "|":
                    buf.append("|")
                    k += 2
                    continue
                if ch == BT:
                    in_code = not in_code
                    buf.append(ch)
                elif ch == "|" and not in_code:
                    parts.append("".join(buf).strip())
                    buf = []
                else:
                    buf.append(ch)
                k += 1
            parts.append("".join(buf).strip())
            return parts

        cells = []
        for row in rows:
            parts = split_row(row)
            if all(re.fullmatch(r":?-{2,}:?", c) for c in parts):
                continue
            cells.append(parts)
        if not cells:
            return
        ncol = max(len(r) for r in cells)
        t = doc.add_table(rows=len(cells), cols=ncol)
        try:
            t.style = "Table Grid"
        except KeyError:
            pass
        t.alignment = WD_TABLE_ALIGNMENT.CENTER

        # 按版心 14.66cm 显式分配列宽，防止 Word 中溢出页边距
        default_w = {2: [0.26, 0.74], 3: [0.30, 0.45, 0.25], 4: [0.10, 0.32, 0.36, 0.22]}
        ws = weights if (weights and len(weights) == ncol) else default_w.get(ncol, [1.0 / ncol] * ncol)
        t.autofit = False
        for ci, wgt in enumerate(ws):
            t.columns[ci].width = Cm(14.66 * wgt)
        for row in t.rows:
            for ci in range(ncol):
                row.cells[ci].width = Cm(14.66 * ws[ci])
        # 表头行跨页重复
        tr = t.rows[0]._tr
        trPr = tr.get_or_add_trPr()
        tblHeader = OxmlElement("w:tblHeader")
        tblHeader.set(qn("w:val"), "true")
        trPr.append(tblHeader)

        # 禁止行内断页，并尽量让整张表保持在同一页
        last = len(t.rows) - 1
        for ri, row in enumerate(t.rows):
            rowPr = row._tr.get_or_add_trPr()
            cantSplit = OxmlElement("w:cantSplit")
            rowPr.append(cantSplit)
            if ri < last:
                for cell in row.cells:
                    for cp in cell.paragraphs:
                        cp.paragraph_format.keep_with_next = True
        for ri, row in enumerate(cells):
            for ci in range(ncol):
                cell = t.cell(ri, ci)
                cell.text = ""
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                no_space(p, 2, 2, 1.15)
                val = row[ci] if ci < len(row) else ""
                add_inline(p, val, 10, bold_all=(ri == 0))
        sp = doc.add_paragraph()
        no_space(sp, 0, 0, 1.0)

    def image(alt, path):
        try:
            w, h = Image.open(path).size
        except Exception:
            w, h = 4, 3
        wid = MAX_IMG_W
        hei = wid * h / w
        if hei > MAX_IMG_H:
            hei = MAX_IMG_H
            wid = hei * w / h
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        no_space(p, 8, 4, 1.0)
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(path, width=Cm(wid))

    def caption(text):
        m = re.match(r"\*\*(图\d+[^*]*?)\*\*[：:](.*)$", text)
        if not m:
            para(text, indent=False, size=10.5)
            return
        head, note = m.group(1).strip(), m.group(2).strip()
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        no_space(p, 0, 3, 1.3)
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.keep_together = True
        r = p.add_run(re.sub(r"^(图\d+)\s*", r"\1 ", head))
        set_run_font(r, "Times New Roman", "黑体", 10.5, True)
        if note:
            q = doc.add_paragraph()
            q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            no_space(q, 0, 8, 1.35)
            q.paragraph_format.first_line_indent = Pt(0)
            add_inline(q, norm_text(note), 10.5)

    src = Path(MD).read_text(encoding="utf-8").split("\n")
    i = 0
    pending_weights = None
    while i < len(src):
        line = src[i]

        if line.startswith(BT * 3):
            i += 1
            buf = []
            while i < len(src) and not src[i].startswith(BT * 3):
                buf.append(src[i])
                i += 1
            i += 1
            code_block(buf)
            continue

        if line.startswith("|"):
            rows = []
            while i < len(src) and src[i].startswith("|"):
                rows.append(src[i])
                i += 1
            table(rows, pending_weights)
            pending_weights = None
            continue

        if line.strip().startswith("<!-- tw:"):
            nums = re.findall(r"[0-9.]+", line)
            pending_weights = [float(x) for x in nums]
            i += 1
            continue

        m = re.match(r"!\[(.*?)\]\((.*?)\)", line)
        if m:
            image(m.group(1), m.group(2))
            i += 1
            continue

        if line.startswith("# "):
            title(line[2:].strip())
            i += 1
            continue
        if line.startswith("## "):
            heading(line[3:].strip(), 1)
            i += 1
            continue
        if line.startswith("### "):
            heading(line[4:].strip(), 2)
            i += 1
            continue
        if line.startswith("#### "):
            heading(line[5:].strip(), 3)
            i += 1
            continue

        if line.strip() == "":
            i += 1
            continue

        if line.startswith("> "):
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Pt(18)
            pf.first_line_indent = Pt(0)
            no_space(p, 2, 2, 1.35)
            add_inline(p, norm_text(line[2:]), 10.5)
            i += 1
            continue

        if line.startswith("- "):
            bullet(line[2:].strip())
            i += 1
            continue

        if re.match(r"^\d+\.\s", line):
            numbered(line.strip())
            i += 1
            continue

        if re.match(r"\*\*图\d+", line):
            caption(line.strip())
            i += 1
            continue

        buf = [line.strip()]
        i += 1
        while i < len(src):
            nxt = src[i]
            if (nxt.strip() == "" or nxt.startswith(("#", "|", "![", "- ", "> "))
                    or nxt.startswith(BT * 3) or nxt.startswith("**")
                    or re.match(r"^\d+\.\s", nxt)):
                break
            buf.append(nxt.strip())
            i += 1
        text = ""
        for seg in buf:
            if text and re.search(r"[A-Za-z0-9]$", text) and re.match(r"[A-Za-z0-9]", seg):
                text += " " + seg
            else:
                text += seg
        para(text)

    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
