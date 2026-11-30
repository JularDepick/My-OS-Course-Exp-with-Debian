# -*- coding: utf-8 -*-
"""把 实验1-实验报告.md 转成 DOCX：以《计算机系统基础》实验报告模版.docx 的复制件为底稿。"""
import os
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

BT = chr(96)
TEMPLATE = "docs/《计算机系统基础》实验报告模版.docx"
MD = "docs/exp1/实验1-实验报告.md"
OUT = "docs/exp1/实验1-实验报告.docx"
import sys
if len(sys.argv) >= 4:
    MD, OUT, IMG_DIR = sys.argv[1], sys.argv[2], sys.argv[3]
else:
    IMG_DIR = os.path.dirname(MD)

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
    s = s.replace("　", " ")
    s = re.sub(r"[ \t]{2,}", " ", s)
    s = re.sub(r"\s+(?=[，。；：、？！）】》」』”’])", "", s)
    s = re.sub(r"(?<=[（【《「『“‘])\s+", "", s)
    cjk = "\u4e00-\u9fff\u3000-\u303f\uff00-\uffef"
    s = re.sub(r"(?<=[" + cjk + r"]) ", "", s)
    s = re.sub(r" (?=[" + cjk + r"])", "", s)
    s = re.sub(r"——\s*", "—— ", s)
    s = re.sub(r"^(\d+\.)\s*(?=\S)", r"\1 ", s)
    return s.strip()


def with_marker(text):
    m = re.match(r"^(\d+(?:\.\d+)*\.?)\s+(.*)$", text.strip())
    if m:
        return m.group(1) + " " + norm_text(m.group(2))
    return norm_text(text)


def norm_code(line):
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
            inner = re.sub(r"^(\d+\.)\s*(?=\S)", r"\1 ", tok[2:-2])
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


def placeholder(name, alt):
    """截图缺失时生成占位图，便于先出稿。"""
    from PIL import ImageDraw
    os.makedirs("temp/exp1ph", exist_ok=True)
    out = os.path.join("temp/exp1ph", os.path.splitext(os.path.basename(name))[0] + ".png")
    im = Image.new("RGB", (1280, 720), (245, 245, 245))
    d = ImageDraw.Draw(im)
    d.rectangle([6, 6, 1273, 713], outline=(170, 170, 170), width=3)
    d.text((520, 350), "截图待插入", fill=(150, 150, 150))
    im.save(out)
    return out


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
        no_space(p, 0, 6)
        r = p.add_run(re.sub(r"[ \t]{2,}", " ", text).strip())
        set_run_font(r, "Times New Roman", "黑体", 22, True)

    def subtitle(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(0)
        no_space(p, 0, 14, 1.3)
        add_inline(p, norm_text(text), 10.5)

    def heading(text, level):
        sizes = {1: 14, 2: 13, 3: 12}
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.keep_with_next = True
        no_space(p, 12 if level == 1 else 8, 6, 1.35)
        txt = re.sub(r"[ \t]{2,}", " ", text.replace(BT, "")).strip()
        r = p.add_run(txt)
        set_run_font(r, "Times New Roman", "黑体", sizes[level], True)

    def para(text, indent=True, size=12):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.first_line_indent = Pt(size * 2) if indent else Pt(0)
        no_space(p, 0, 4, 1.5)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_inline(p, norm_text(text), size)
        return p

    def bullet(text, level=0, size=12):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Pt(24 + 18 * level)
        pf.first_line_indent = Pt(-12)
        no_space(p, 0, 3, 1.5)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        mark = "· " if level else "• "
        r = p.add_run(mark)
        set_run_font(r, "Times New Roman", "宋体", size)
        add_inline(p, norm_text(text), size)

    def numbered(text, level=0, size=12):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Pt(28 + 18 * level)
        pf.first_line_indent = Pt(-14)
        no_space(p, 0, 3, 1.5)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_inline(p, with_marker(text), size)

    def code_block(lines):
        for idx, raw in enumerate(lines):
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.first_line_indent = Pt(0)
            pf.left_indent = Pt(12)
            no_space(p, 5 if idx == 0 else 0, 5 if idx == len(lines) - 1 else 0, 1.0)
            shade(p)
            r = p.add_run(norm_code(raw) if raw else " ")
            set_run_font(r, "Consolas", "宋体", 8.5)

    def auto_weights(cells):
        ncol = max(len(r) for r in cells)
        lens = []
        for ci in range(ncol):
            tot = 0
            for row in cells:
                v = row[ci] if ci < len(row) else ""
                v = v.replace("**", "")
                v = v.replace(BT, "")
                tot = max(tot, len(v))
            lens.append(max(tot, 4) ** 0.55)
        s = sum(lens)
        w = [x / s for x in lens]
        w = [max(0.08, x) for x in w]
        s2 = sum(w)
        return [x / s2 for x in w]

    def table(rows):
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
        ws = auto_weights(cells)
        t.autofit = False
        for ci, wgt in enumerate(ws):
            t.columns[ci].width = Cm(14.66 * wgt)
        for row in t.rows:
            for ci in range(ncol):
                row.cells[ci].width = Cm(14.66 * ws[ci])
        tr = t.rows[0]._tr
        trPr = tr.get_or_add_trPr()
        tblHeader = OxmlElement("w:tblHeader")
        tblHeader.set(qn("w:val"), "true")
        trPr.append(tblHeader)
        last = len(t.rows) - 1
        for ri, row in enumerate(t.rows):
            rowPr = row._tr.get_or_add_trPr()
            rowPr.append(OxmlElement("w:cantSplit"))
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
        full = os.path.join(IMG_DIR, path)
        if not os.path.exists(full):
            full = placeholder(path, alt)
        try:
            w, h = Image.open(full).size
        except Exception:
            w, h = 4, 3
        wid = MAX_IMG_W
        hei = wid * h / w
        if hei > MAX_IMG_H:
            hei = MAX_IMG_H
            wid = hei * w / h
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        no_space(p, 8, 2, 1.0)
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(full, width=Cm(wid))
        cap = re.sub(r"[（(]\s*\d+\.png\s*[）)]\s*$", "", alt).strip()
        q = doc.add_paragraph()
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        no_space(q, 0, 10, 1.25)
        q.paragraph_format.first_line_indent = Pt(0)
        q.paragraph_format.keep_together = True
        m = re.match(r"^(图\s*\d+)[\s　]*(.*)$", cap)
        if m:
            r = q.add_run(m.group(1) + " ")
            set_run_font(r, "Times New Roman", "黑体", 10.5, True)
            add_inline(q, m.group(2), 10.5)
        else:
            add_inline(q, cap, 10.5)

    src_lines = Path(MD).read_text(encoding="utf-8").split("\n")
    i = 0
    while i < len(src_lines):
        line = src_lines[i]

        if line.startswith(BT * 3):
            i += 1
            buf = []
            while i < len(src_lines) and not src_lines[i].startswith(BT * 3):
                buf.append(src_lines[i])
                i += 1
            i += 1
            code_block(buf)
            continue

        if line.startswith("|"):
            rows = []
            while i < len(src_lines) and src_lines[i].startswith("|"):
                rows.append(src_lines[i])
                i += 1
            table(rows)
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

        if line.startswith("> "):
            q = line[2:].strip()
            if "《计算机系统基础》实验报告" in q or "学号：" in q:
                i += 1
                continue
            if q.startswith("实验环境"):
                subtitle(q)
                i += 1
                continue
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Pt(18)
            pf.first_line_indent = Pt(0)
            no_space(p, 2, 2, 1.35)
            add_inline(p, norm_text(q), 10.5)
            i += 1
            continue

        m = re.match(r"^(\s*)[-*]\s+(.*)$", line)
        if m:
            level = 1 if len(m.group(1)) >= 2 else 0
            bullet(m.group(2).strip(), level)
            i += 1
            continue

        if line.strip() == "":
            i += 1
            continue

        if re.fullmatch(r"-{3,}", line.strip()):
            i += 1
            continue

        m = re.match(r"^(\s*)(\d+\.)\s+(.*)$", line)
        if m:
            numbered(m.group(2) + " " + m.group(3), 1 if len(m.group(1)) >= 2 else 0)
            i += 1
            continue

        buf = [line.strip()]
        i += 1
        while i < len(src_lines):
            nxt = src_lines[i]
            if (nxt.strip() == "" or nxt.startswith(("#", "|", "![", "> "))
                    or nxt.startswith(BT * 3) or re.match(r"^\s*[-*]\s+", nxt)
                    or re.match(r"^\s*\d+\.\s", nxt) or re.fullmatch(r"-{3,}", nxt.strip())):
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
