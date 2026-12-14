"""Builds the research paper (IEEE two-column conference style) as DOCX and PDF.
Run: python docs/paper_build/make_figures.py   (once, after training)
     python docs/paper_build/build_paper.py
"""
import html
import re
import sys
from pathlib import Path

from PIL import Image as PILImage

sys.path.insert(0, str(Path(__file__).parent))
import paper_content as K  # noqa: E402

OUT = K.ROOT / "docs" / "Rainfall_Intensity_Research_Paper"
PAGE_W, PAGE_H = 8.27, 11.69                       # A4, inches
ML = MR = 0.7
MT, MB, GAP = 0.75, 0.9, 0.24
COL_W = (PAGE_W - ML - MR - GAP) / 2               # 3.315 in

ROMAN = {}


def roman(tag):                                    # "Table III" -> "TABLE III"
    return tag.upper()


def runs(text):
    """Parse limited inline markup -> list of (text, bold, italic, sub, sup)."""
    out, st = [], {"b": 0, "i": 0, "sub": 0, "sup": 0}
    for tok in re.split(r"(</?(?:b|i|sub|sup)>)", text):
        m = re.fullmatch(r"<(/?)(b|i|sub|sup)>", tok)
        if m:
            st[m.group(2)] += -1 if m.group(1) else 1
        elif tok:
            out.append((html.unescape(tok), st["b"] > 0, st["i"] > 0, st["sub"] > 0, st["sup"] > 0))
    return out


def img_h(path, w):
    iw, ih = PILImage.open(path).size
    return w * ih / iw


# =============================================================================== DOCX
def build_docx():
    from docx import Document
    from docx.enum.section import WD_SECTION
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor

    doc = Document()
    s0 = doc.sections[0]
    s0.page_width, s0.page_height = Inches(PAGE_W), Inches(PAGE_H)
    s0.left_margin, s0.right_margin = Inches(ML), Inches(MR)
    s0.top_margin, s0.bottom_margin = Inches(MT), Inches(MB)

    st = doc.styles

    def font(style, size, bold=False, italic=False, small_caps=False):
        f = style.font
        f.name, f.size, f.bold, f.italic, f.small_caps = "Times New Roman", Pt(size), bold, italic, small_caps
        f.color.rgb = RGBColor(0, 0, 0)
        style.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Times New Roman")

    font(st["Normal"], 10)
    pf = st["Normal"].paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(0), Pt(0), 1.0
    pf.first_line_indent, pf.alignment = Inches(0.17), WD_ALIGN_PARAGRAPH.JUSTIFY
    h1, h2 = st["Heading 1"], st["Heading 2"]
    font(h1, 10, small_caps=True); font(h2, 10, italic=True)
    for h, before, after, al in [(h1, 9, 4, WD_ALIGN_PARAGRAPH.CENTER), (h2, 5, 2, WD_ALIGN_PARAGRAPH.LEFT)]:
        h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(before), Pt(after)
        h.paragraph_format.alignment, h.paragraph_format.first_line_indent = al, Inches(0)
        h.paragraph_format.keep_with_next = True

    def para(text, size=None, align=None, indent=None, before=0, after=0, bold_all=False, italic_all=False,
             style=None, keep_next=False):
        p = doc.add_paragraph(style=style)
        for t, b, i, sb, sp in runs(text):
            r = p.add_run(t)
            r.bold, r.italic = (b or bold_all) or None, (i or italic_all) or None
            if sb: r.font.subscript = True
            if sp: r.font.superscript = True
            if size: r.font.size = Pt(size)
        f = p.paragraph_format
        if align is not None: f.alignment = align
        if indent is not None: f.first_line_indent = Inches(indent)
        f.space_before, f.space_after = Pt(before), Pt(after)
        if keep_next: f.keep_with_next = True
        return p

    C = WD_ALIGN_PARAGRAPH.CENTER
    # ---- title block (single column)
    para(K.TITLE, size=22, align=C, indent=0, after=12)
    para(", ".join(K.AUTHORS), size=11, align=C, indent=0, after=2)
    for a in K.AFFIL:
        para(a, size=10, align=C, indent=0, italic_all=True)
    para("", indent=0, after=6)

    # ---- two-column section
    s1 = doc.add_section(WD_SECTION.CONTINUOUS)
    cols = s1._sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols"); s1._sectPr.append(cols)
    cols.set(qn("w:num"), "2"); cols.set(qn("w:space"), str(int(GAP * 1440)))

    p = para("", indent=0, after=6)
    r = p.add_run("Abstract—"); r.bold = r.italic = True; r.font.size = Pt(9)
    for t, b, i, sb, sp in runs(K.ABSTRACT):
        r = p.add_run(t); r.bold = True; r.font.size = Pt(9); r.italic = i or None
    p = para("", indent=0, after=6)
    r = p.add_run("Index Terms—"); r.bold = r.italic = True; r.font.size = Pt(9)
    r = p.add_run(K.KEYWORDS + "."); r.bold = True; r.font.size = Pt(9)

    def borders(tbl):
        tblPr = tbl._tbl.tblPr
        b = OxmlElement("w:tblBorders")
        for edge, val in [("top", "single"), ("left", "nil"), ("bottom", "single"), ("right", "nil"),
                          ("insideH", "nil"), ("insideV", "nil")]:
            e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), val)
            if val == "single": e.set(qn("w:sz"), "8"); e.set(qn("w:color"), "000000")
            b.append(e)
        # schema order: ... tblInd, tblBorders, shd, tblLayout, tblCellMar, tblLook
        lay = tblPr.find(qn("w:tblLayout"))         # autofit=False already wrote one
        if lay is None:
            lay = OxmlElement("w:tblLayout")
            look = tblPr.find(qn("w:tblLook"))
            look.addprevious(lay) if look is not None else tblPr.append(lay)
        lay.set(qn("w:type"), "fixed")
        lay.addprevious(b)

    def cell_bottom(cell):
        tcPr = cell._tc.get_or_add_tcPr()
        tb = OxmlElement("w:tcBorders"); e = OxmlElement("w:bottom")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "000000")
        tb.append(e); tcPr.append(tb)

    for blk in K.B:
        kind = blk[0]
        if kind == "h1":
            doc.add_paragraph(blk[1], style="Heading 1")
        elif kind == "h2":
            doc.add_paragraph(blk[1], style="Heading 2")
        elif kind == "p":
            para(blk[1])
        elif kind == "item":
            p = para(blk[1] + "\t" + blk[2], indent=-0.2)
            p.paragraph_format.left_indent = Inches(0.37)
            p.paragraph_format.tab_stops.add_tab_stop(Inches(0.37))
        elif kind == "eq":
            p = para("\t" + blk[1] + f"\t({blk[2]})", indent=0, before=3, after=3)
            ts = p.paragraph_format.tab_stops
            ts.add_tab_stop(Inches(COL_W / 2), WD_TAB_ALIGNMENT.CENTER)
            ts.add_tab_stop(Inches(COL_W - 0.02), WD_TAB_ALIGNMENT.RIGHT)
        elif kind == "fig":
            _, path, tag, cap = blk
            p = para("", align=C, indent=0, before=6, keep_next=True)
            p.add_run().add_picture(str(path), width=Inches(COL_W - 0.05))
            para(f"<b>{tag}.</b> {cap}", size=8, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=0, after=8)
        elif kind == "table":
            _, tag, title, head, rows, fr = blk
            para(roman(tag), size=8, align=C, indent=0, before=8, keep_next=True)
            para(title, size=8, align=C, indent=0, after=3, keep_next=True)
            t = doc.add_table(rows=1 + len(rows), cols=len(head))
            t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
            borders(t)
            widths = [Inches((COL_W - 0.05) * f) for f in fr]
            for ri, cells in enumerate([head] + rows):
                tr = t.rows[ri]
                if ri == 0:
                    trPr = tr._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); trPr.append(th)
                for ci, txt in enumerate(cells):
                    c = tr.cells[ci]; c.width = widths[ci]
                    p = c.paragraphs[0]
                    p.paragraph_format.first_line_indent = Inches(0)
                    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT if ci == 0 else C
                    if any(len(r[ci]) > 30 for r in rows):
                        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p.paragraph_format.keep_with_next = ri < len(rows)
                    for tx, b, i, sb, sp in runs(txt):
                        r = p.add_run(tx); r.font.size = Pt(8)
                        r.bold = (b or ri == 0) or None; r.italic = i or None
                        if sb: r.font.subscript = True
                        if sp: r.font.superscript = True
                    if ri == 0: cell_bottom(c)
            para("", indent=0, after=4)

    doc.add_paragraph("References", style="Heading 1")
    for n, ref in enumerate(K.REFERENCES, 1):
        p = para(f"[{n}]\t" + ref, size=8, indent=-0.3, after=1)
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(0.3))

    zoom = doc.settings.element.find(qn("w:zoom"))
    if zoom is not None:
        zoom.set(qn("w:percent"), "100")
    cp = doc.core_properties
    cp.title, cp.author = K.TITLE, ", ".join(K.AUTHORS)
    doc.save(str(OUT) + ".docx")


# =============================================================================== PDF
def build_pdf():
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (BaseDocTemplate, Frame, FrameBreak, Image, KeepTogether, NextPageTemplate,
                                    PageTemplate, Paragraph, Spacer, Table, TableStyle)
    from reportlab.lib.fonts import addMapping
    from fontTools.ttLib import TTFont as FT

    fd = Path("C:/Windows/Fonts")
    for nm, f in [("TNR", "times.ttf"), ("TNR-B", "timesbd.ttf"), ("TNR-I", "timesi.ttf"), ("TNR-BI", "timesbi.ttf")]:
        pdfmetrics.registerFont(TTFont(nm, str(fd / f)))
    for b, i, nm in [(0, 0, "TNR"), (1, 0, "TNR-B"), (0, 1, "TNR-I"), (1, 1, "TNR-BI")]:
        addMapping("TNR", b, i, nm)

    # glyph check: every character must exist in Times New Roman
    cmap = FT(str(fd / "times.ttf"))["cmap"].getBestCmap()
    alltext = K.TITLE + K.ABSTRACT + "".join(str(x) for b in K.B for x in b) + "".join(K.REFERENCES)
    missing = sorted({ch for ch in alltext if ord(ch) > 127 and ord(ch) not in cmap})
    if missing:
        raise SystemExit(f"Glyphs missing from Times New Roman: {missing}")

    W, H = PAGE_W * inch, PAGE_H * inch
    cw = COL_W * inch
    S = dict(fontName="TNR")
    body = ParagraphStyle("body", **S, fontSize=10, leading=11.6, alignment=TA_JUSTIFY, firstLineIndent=12)
    s_title = ParagraphStyle("t", **S, fontSize=22, leading=26, alignment=TA_CENTER, spaceAfter=12)
    s_auth = ParagraphStyle("a", **S, fontSize=11, leading=13, alignment=TA_CENTER, spaceAfter=3)
    s_aff = ParagraphStyle("af", fontName="TNR-I", fontSize=10, leading=12, alignment=TA_CENTER)
    s_abs = ParagraphStyle("abs", fontName="TNR-B", fontSize=9, leading=10.4, alignment=TA_JUSTIFY, spaceAfter=7)
    s_h1 = ParagraphStyle("h1", **S, fontSize=10, leading=12, alignment=TA_CENTER, spaceBefore=9, spaceAfter=4)
    s_h2 = ParagraphStyle("h2", fontName="TNR-I", fontSize=10, leading=12, alignment=TA_LEFT, spaceBefore=5,
                          spaceAfter=2)
    s_cap = ParagraphStyle("cap", **S, fontSize=8, leading=9.4, alignment=TA_JUSTIFY, spaceBefore=3, spaceAfter=9)
    s_tcap = ParagraphStyle("tcap", **S, fontSize=8, leading=9.6, alignment=TA_CENTER, spaceAfter=3)
    s_cell = ParagraphStyle("cell", **S, fontSize=8, leading=9.2, alignment=TA_CENTER)
    s_cellL = ParagraphStyle("cellL", parent=s_cell, alignment=TA_LEFT)
    s_eq = ParagraphStyle("eq", **S, fontSize=10, leading=13, alignment=TA_CENTER)
    s_eqn = ParagraphStyle("eqn", **S, fontSize=10, leading=13, alignment=2)
    s_ref = ParagraphStyle("ref", **S, fontSize=8, leading=9.4, alignment=TA_LEFT, leftIndent=20,
                           bulletIndent=0, spaceAfter=2, bulletFontName="TNR", bulletFontSize=8)
    s_item = ParagraphStyle("item", parent=body, firstLineIndent=0, leftIndent=26, bulletIndent=12,
                            bulletFontName="TNR", bulletFontSize=10)

    def P(t, s):
        fs = s.fontSize
        t = t.replace("<sub>", f"<sub rise={0.2 * fs:.1f} size={0.72 * fs:.1f}>")
        t = t.replace("<sup>", f"<super rise={0.38 * fs:.1f} size={0.72 * fs:.1f}>").replace("</sup>", "</super>")
        return Paragraph(t, s)

    def smallcaps(t):  # emulate small caps: capitals at full size, rest smaller uppercase
        return re.sub(r"[a-z]+", lambda m: f"<font size=8>{m.group(0).upper()}</font>", t)

    title_flow = [P(K.TITLE, s_title), P(", ".join(K.AUTHORS), s_auth)] + [P(a, s_aff) for a in K.AFFIL]
    th = sum(f.wrap(W - (ML + MR) * inch, H)[1] for f in title_flow) + 12 + 3 + 18

    story = list(title_flow) + [FrameBreak(), NextPageTemplate("later")]
    story += [P("<i>Abstract</i>—" + K.ABSTRACT, s_abs), P("<i>Index Terms</i>—" + K.KEYWORDS + ".", s_abs)]

    pending_h = []
    for blk in K.B:
        kind = blk[0]
        if kind == "h1":
            story.append(P(smallcaps(blk[1]), s_h1))
        elif kind == "h2":
            story.append(P(blk[1], s_h2))
        elif kind == "p":
            story.append(P(blk[1], body))
        elif kind == "item":
            story.append(Paragraph(blk[2], s_item, bulletText=blk[1]))
        elif kind == "eq":
            t = Table([[P(blk[1], s_eq), P(f"({blk[2]})", s_eqn)]], colWidths=[cw - 28, 28])
            t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 3),
                                   ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                                   ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
            story.append(t)
        elif kind == "fig":
            _, path, tag, cap = blk
            w = cw - 2
            story.append(KeepTogether([Spacer(1, 4), Image(str(path), width=w, height=img_h(path, w)),
                                       P(f"{tag}. {cap}", s_cap)]))
        elif kind == "table":
            _, tag, title, head, rows, fr = blk
            left = [j == 0 or any(len(r[j]) > 30 for r in rows) for j in range(len(head))]
            data = [[P(f"<b>{h}</b>", s_cellL if left[j] else s_cell) for j, h in enumerate(head)]]
            for r in rows:
                data.append([P(c, s_cellL if left[j] else s_cell) for j, c in enumerate(r)])
            t = Table(data, colWidths=[(cw - 2) * f for f in fr], repeatRows=1)
            t.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 0.8, "black"),
                                   ("LINEBELOW", (0, 0), (-1, 0), 0.5, "black"),
                                   ("LINEBELOW", (0, -1), (-1, -1), 0.8, "black"),
                                   ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                   ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
                                   ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]))
            story.append(KeepTogether([Spacer(1, 6), P(roman(tag), s_tcap), P(title, s_tcap), t, Spacer(1, 8)]))

    story.append(P(smallcaps("References"), s_h1))
    for n, ref in enumerate(K.REFERENCES, 1):
        story.append(Paragraph(ref, s_ref, bulletText=f"[{n}]"))

    x1, x2 = ML * inch, ML * inch + cw + GAP * inch
    top, bot = H - MT * inch, MB * inch
    first = [Frame(ML * inch, top - th, W - (ML + MR) * inch, th, id="title", leftPadding=0, rightPadding=0,
                   topPadding=0, bottomPadding=0),
             Frame(x1, bot, cw, top - th - bot, id="c1", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
             Frame(x2, bot, cw, top - th - bot, id="c2", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)]
    later = [Frame(x, bot, cw, top - bot, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
             for x in (x1, x2)]

    def footer(c, d):
        c.setFont("TNR", 8); c.drawCentredString(W / 2, 0.5 * inch, str(d.page))

    doc = BaseDocTemplate(str(OUT) + ".pdf", pagesize=(W, H), title=K.TITLE, author=", ".join(K.AUTHORS),
                          subject="Research paper: rainfall intensity prediction")
    doc.addPageTemplates([PageTemplate("first", first, onPage=footer), PageTemplate("later", later, onPage=footer)])
    doc.build(story)


if __name__ == "__main__":
    build_docx()
    build_pdf()
    print("Wrote", str(OUT) + ".docx", "and .pdf")
