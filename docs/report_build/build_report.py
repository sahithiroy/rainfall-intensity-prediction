"""Builds the project report as DOCX and PDF from content.py.
Run: python docs/report_build/build_report.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import content as K  # noqa: E402

DOCS = K.ROOT / "docs"
NAME = "Rainfall_Intensity_Prediction_Project_Report"

FIGS = [b for b in K.B if b[0] == "figure"]
TABS = [b for b in K.B if b[0] == "table"]


def parts(text):
    """split '**bold**' markup into (text, bold) runs"""
    out = []
    for i, seg in enumerate(re.split(r"\*\*", text)):
        if seg: out.append((seg, i % 2 == 1))
    return out


# =============================================================================== DOCX
def build_docx():
    from docx import Document
    from docx.enum.section import WD_SECTION
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor

    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Inches(11.69), Inches(8.27)          # A4
    sec.left_margin, sec.right_margin = Inches(1.25), Inches(1.0)
    sec.top_margin, sec.bottom_margin = Inches(1.0), Inches(1.0)
    TEXT_W = 8.27 - 2.25

    st = doc.styles
    def font(style, size, bold=False, italic=False, name="Times New Roman"):
        f = style.font; f.name, f.size, f.bold, f.italic = name, Pt(size), bold, italic
        f.color.rgb = RGBColor(0, 0, 0)
        style.element.rPr.rFonts.set(qn("w:eastAsia"), name)
    font(st["Normal"], 12)
    pf = st["Normal"].paragraph_format
    pf.line_spacing_rule, pf.space_after, pf.alignment = WD_LINE_SPACING.ONE_POINT_FIVE, Pt(6), WD_ALIGN_PARAGRAPH.JUSTIFY
    for lvl, size, before, after in [(1, 16, 0, 18), (2, 14, 14, 6), (3, 12, 10, 4)]:
        s = st[f"Heading {lvl}"]; font(s, size, bold=True)
        s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(before), Pt(after)
        s.paragraph_format.keep_with_next = True
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER if lvl == 1 else WD_ALIGN_PARAGRAPH.LEFT
        s.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    for nm in ["FigureCaption", "TableCaption"]:
        s = st.add_style(nm, 1); s.base_style = st["Normal"]; font(s, 11, bold=True)
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(4), Pt(10)
    code = st.add_style("CodeBlock", 1); font(code, 8.5, name="Courier New")
    code.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    code.paragraph_format.space_after = Pt(0); code.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    def para(text="", style=None, align=None, size=None, bold=None, italic=False, after=None, before=None):
        p = doc.add_paragraph(style=style)
        for t, b in parts(text):
            r = p.add_run(t); r.bold = True if b else bold; r.italic = italic or None
            if size: r.font.size = Pt(size)
        if align is not None: p.alignment = align
        if after is not None: p.paragraph_format.space_after = Pt(after)
        if before is not None: p.paragraph_format.space_before = Pt(before)
        return p

    def page_break():
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def field(p, instr, placeholder):
        r = p.add_run(); fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "begin"); r._r.append(fc)
        r = p.add_run(); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr; r._r.append(it)
        r = p.add_run(); fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "separate"); r._r.append(fc)
        p.add_run(placeholder)
        r = p.add_run(); fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "end"); r._r.append(fc)

    def shade(cell, fill):
        tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
        sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), fill); tcPr.append(sh)

    def table(caption, header, rows, ratios):
        para(caption, style="TableCaption")
        t = doc.add_table(rows=1 + len(rows), cols=len(header)); t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        tot = sum(ratios); widths = [Inches(TEXT_W * r / tot) for r in ratios]
        for i, rowvals in enumerate([header] + rows):
            for j, v in enumerate(rowvals):
                c = t.cell(i, j); c.width = widths[j]
                p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(str(v)); r.font.size = Pt(10); r.bold = i == 0
                if i == 0: shade(c, "D9E2F3")
        for row in t.rows:                      # keep header row repeating
            pass
        trPr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
        doc.add_paragraph().paragraph_format.space_after = Pt(2)

    def figure(f, caption, w):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True; p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        p.add_run().add_picture(str(K.OUT / f), width=Inches(min(w, TEXT_W)))
        para(caption, style="FigureCaption")

    def code_block(text):
        for line in text.splitlines() or [""]:
            p = doc.add_paragraph(style="CodeBlock")
            p.add_run(line if line else " ")
            pPr = p._p.get_or_add_pPr(); sh = OxmlElement("w:shd")
            sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), "F2F2F2"); pPr.append(sh)
        doc.add_paragraph().paragraph_format.space_after = Pt(2)

    def numbered(items):
        for i, it in enumerate(items, 1):
            p = para(f"{i}. " + it)
            p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Inches(0.35), Inches(-0.3)

    def bullets(items):
        for it in items:
            p = doc.add_paragraph(style="List Bullet")
            for t, b in parts(it):
                r = p.add_run(t); r.bold = b or None
            p.paragraph_format.space_after = Pt(4)

    C = WD_ALIGN_PARAGRAPH.CENTER
    # ---------------- title page
    para(K.TITLE, align=C, size=18, bold=True, before=24, after=18)
    para("A Project Report submitted in partial fulfilment of the requirements for the award of the degree of",
         align=C, italic=True, after=6)
    para("BACHELOR OF TECHNOLOGY", align=C, size=14, bold=True, after=2)
    para("in", align=C, italic=True, after=2)
    para("COMPUTER SCIENCE AND ENGINEERING", align=C, size=14, bold=True, after=18)
    para("Submitted by", align=C, italic=True, after=6)
    for n, r in K.STUDENTS:
        para(f"{n}  ({r})", align=C, bold=True, after=0)
    para("", after=12)
    para("Under the guidance of", align=C, italic=True, after=4)
    para("______________________", align=C, bold=True, after=0)
    para("(Designation)", align=C, after=30)
    para(K.DEPT, align=C, bold=True, size=13, after=2)
    para(K.COLLEGE, align=C, bold=True, size=14, after=2)
    para(K.COLLEGE2, align=C, after=2)
    para(K.YEAR, align=C, bold=True)

    # ---------------- new section: page numbers from here
    new = doc.add_section(WD_SECTION.NEW_PAGE)
    new.footer.is_linked_to_previous = False
    fp = new.footer.paragraphs[0]; fp.alignment = C
    field(fp, "PAGE", "1")
    doc.sections[0].footer.is_linked_to_previous = False

    # certificate
    para(K.COLLEGE, align=C, bold=True, size=14, after=0)
    para(K.COLLEGE2, align=C, after=0)
    para(K.DEPT, align=C, bold=True, after=24)
    para("CERTIFICATE", align=C, bold=True, size=16, after=18)
    for chunk in K.CERTIFICATE:
        if chunk == "__STUDENTS__":
            for n, r in K.STUDENTS:
                para(f"{n}  ({r})", align=C, bold=True, after=0)
            para("", after=6)
        else:
            para(chunk)
    para("", after=60)
    t = doc.add_table(rows=2, cols=2)
    for j, (a, b) in enumerate([("Project Guide", "Head of the Department"), ("", "")]):
        pass
    labels = [["______________________", "______________________"], ["Project Guide", "Head of the Department"]]
    for i in range(2):
        for j in range(2):
            p = t.cell(i, j).paragraphs[0]; p.alignment = C; p.add_run(labels[i][j]).bold = i == 1
    para("", after=40)
    para("External Examiner: ______________________", align=WD_ALIGN_PARAGRAPH.LEFT)
    page_break()
    # declaration
    para("DECLARATION", align=C, bold=True, size=16, after=18)
    para(K.DECLARATION)
    para("", after=36)
    t = doc.add_table(rows=len(K.STUDENTS), cols=2)
    for i, (n, r) in enumerate(K.STUDENTS):
        t.cell(i, 0).paragraphs[0].add_run(f"{n} ({r})")
        t.cell(i, 1).paragraphs[0].add_run("Signature: ________________")
    para("", after=12)
    para("Place: Tirupati", align=WD_ALIGN_PARAGRAPH.LEFT, after=0)
    para("Date:", align=WD_ALIGN_PARAGRAPH.LEFT)
    page_break()
    # acknowledgement
    para("ACKNOWLEDGEMENT", align=C, bold=True, size=16, after=18)
    for a in K.ACK: para(a)
    page_break()
    # abstract
    para("ABSTRACT", align=C, bold=True, size=16, after=18)
    for a in K.ABSTRACT: para(a)
    page_break()
    # contents / lists (Word fields, filled when the document is opened)
    para("TABLE OF CONTENTS", align=C, bold=True, size=16, after=12)
    field(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u', "Right-click here and choose Update Field to build the table of contents.")
    page_break()
    para("LIST OF FIGURES", align=C, bold=True, size=16, after=12)
    field(doc.add_paragraph(), 'TOC \\h \\z \\t "FigureCaption,1"', "Right-click here and choose Update Field.")
    para("", after=12)
    para("LIST OF TABLES", align=C, bold=True, size=16, after=12)
    field(doc.add_paragraph(), 'TOC \\h \\z \\t "TableCaption,1"', "Right-click here and choose Update Field.")

    # ---------------- chapters
    ch = 0
    for b in K.B:
        k = b[0]
        if k == "h1":
            ch += 1; page_break()
            para(f"CHAPTER {ch}", align=C, bold=True, size=14, after=4)
            doc.add_heading(f"{ch}. {b[1]}" if False else b[1], level=1)
        elif k == "h2": doc.add_heading(b[1], level=2)
        elif k == "h3": doc.add_heading(b[1], level=3)
        elif k == "p": para(b[1])
        elif k == "bullets": bullets(b[1])
        elif k == "numbered": numbered(b[1])
        elif k == "table": table(*b[1:])
        elif k == "figure": figure(*b[1:])
        elif k == "code": code_block(b[1])
        elif k == "eq": para(b[1], align=C, italic=True)
        elif k == "pagebreak": page_break()
    page_break()
    doc.add_heading("REFERENCES", level=1)
    for i, r in enumerate(K.REFERENCES, 1):
        p = para(f"[{i}] {r}", align=WD_ALIGN_PARAGRAPH.LEFT)
        p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Inches(0.45), Inches(-0.45)
    page_break()
    doc.add_heading("APPENDIX A: SOURCE CODE", level=1)
    for h, f in K.APPENDIX:
        doc.add_heading(h, level=2)
        code_block(Path(f).read_text(encoding="utf-8"))

    # ask Word to refresh TOC / list fields on open
    s = doc.settings.element
    for z in s.findall(qn("w:zoom")):
        z.set(qn("w:percent"), "100")
    uf = OxmlElement("w:updateFields"); uf.set(qn("w:val"), "true")
    after = [qn(f"w:{t}") for t in ["hdrShapeDefaults", "footnotePr", "endnotePr", "compat", "docVars", "rsids",
                                    "mathPr", "attachedSchema", "themeFontLang", "clrSchemeMapping"]]
    anchor = next((c for c in s if c.tag in after), None)   # schema order: updateFields comes before these
    anchor.addprevious(uf) if anchor is not None else s.append(uf)
    out = DOCS / f"{NAME}.docx"; doc.save(out); return out


# =============================================================================== PDF
def build_pdf():
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, NextPageTemplate, PageBreak,
                                    PageTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle)
    from reportlab.platypus.tableofcontents import TableOfContents

    FD = Path("C:/Windows/Fonts")
    for nm, f in [("TNR", "times.ttf"), ("TNR-B", "timesbd.ttf"), ("TNR-I", "timesi.ttf"), ("TNR-BI", "timesbi.ttf"),
                  ("Mono", "cour.ttf")]:
        pdfmetrics.registerFont(TTFont(nm, str(FD / f)))
    pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-B", italic="TNR-I", boldItalic="TNR-BI")
    mono_cmap = pdfmetrics.getFont("Mono").face.charToGlyph
    tnr_cmap = pdfmetrics.getFont("TNR").face.charToGlyph

    def clean(s, cmap):  # glyphs the font cannot draw (emoji in source code) -> visible <U+XXXX> code
        return "".join(ch if (ord(ch) in cmap or ch in "\n\t") else
                       ("" if ord(ch) == 0xFE0F else f"<U+{ord(ch):04X}>") for ch in s)

    def mk(text):
        text = clean(text, tnr_cmap).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return "".join(f"<b>{t}</b>" if b else t for t, b in parts(text))

    S = {
        "body": ParagraphStyle("body", fontName="TNR", fontSize=12, leading=18, alignment=TA_JUSTIFY, spaceAfter=6),
        "c": ParagraphStyle("c", fontName="TNR", fontSize=12, leading=16, alignment=TA_CENTER),
        "h1": ParagraphStyle("h1", fontName="TNR-B", fontSize=16, leading=20, alignment=TA_CENTER, spaceAfter=18),
        "chap": ParagraphStyle("chap", fontName="TNR-B", fontSize=14, leading=18, alignment=TA_CENTER, spaceAfter=4),
        "h2": ParagraphStyle("h2", fontName="TNR-B", fontSize=14, leading=18, spaceBefore=12, spaceAfter=6),
        "h3": ParagraphStyle("h3", fontName="TNR-B", fontSize=12, leading=15, spaceBefore=8, spaceAfter=4),
        "cap": ParagraphStyle("cap", fontName="TNR-B", fontSize=11, leading=14, alignment=TA_CENTER, spaceBefore=4, spaceAfter=10),
        "cell": ParagraphStyle("cell", fontName="TNR", fontSize=10, leading=12),
        "cellb": ParagraphStyle("cellb", fontName="TNR-B", fontSize=10, leading=12),
        "bul": ParagraphStyle("bul", fontName="TNR", fontSize=12, leading=17, alignment=TA_JUSTIFY, leftIndent=18,
                              bulletIndent=4, spaceAfter=4),
        "eq": ParagraphStyle("eq", fontName="TNR-I", fontSize=12, leading=18, alignment=TA_CENTER, spaceAfter=6),
        "code": ParagraphStyle("code", fontName="Mono", fontSize=7.6, leading=9.2, backColor=colors.HexColor("#F2F2F2"),
                               borderPadding=4, spaceAfter=8),
        "ref": ParagraphStyle("ref", fontName="TNR", fontSize=11.5, leading=16, leftIndent=26, firstLineIndent=-26,
                              spaceAfter=6),
        "toc0": ParagraphStyle("toc0", fontName="TNR-B", fontSize=12, leading=18, leftIndent=0),
        "toc1": ParagraphStyle("toc1", fontName="TNR", fontSize=11.5, leading=16, leftIndent=22),
        "lof": ParagraphStyle("lof", fontName="TNR", fontSize=11.5, leading=16),
    }
    W, H = A4
    LM, RM, TM, BM = 1.25 * inch, 1.0 * inch, 1.0 * inch, 1.0 * inch
    TW = W - LM - RM

    class ListOf(TableOfContents):
        """list of figures / tables: only listens to its own notification kind"""
        def __init__(self, kind, **kw):
            super().__init__(**kw); self._kind = kind
        def notify(self, kind, stuff):
            if kind == self._kind: self.addEntry(*stuff)

    class Doc(BaseDocTemplate):
        def afterFlowable(self, f):
            kind = getattr(f, "_entry", None)
            if kind == "toc0": self.notify("TOCEntry", (0, f._text, self.page))
            elif kind == "toc1": self.notify("TOCEntry", (1, f._text, self.page))
            elif kind == "fig": self.notify("FigEntry", (0, f._text, self.page))
            elif kind == "tab": self.notify("TabEntry", (0, f._text, self.page))

    def footer(c, d):
        c.setFont("TNR", 10); c.drawCentredString(W / 2, 0.55 * inch, str(d.page - 1))

    doc = Doc(str(DOCS / f"{NAME}.pdf"), pagesize=A4, leftMargin=LM, rightMargin=RM, topMargin=TM, bottomMargin=BM,
              title=K.TITLE.title(), author="Batch 11, Dept. of CSE, SVCE Tirupati")
    fr = Frame(LM, BM, TW, H - TM - BM, id="f")
    doc.addPageTemplates([PageTemplate("title", [fr]), PageTemplate("body", [fr], onPage=footer)])
    doc.lof = ListOf("FigEntry", levelStyles=[S["lof"]], dotsMinLevel=0)
    doc.lot = ListOf("TabEntry", levelStyles=[S["lof"]], dotsMinLevel=0)
    toc = TableOfContents(levelStyles=[S["toc0"], S["toc1"]], dotsMinLevel=0)

    story = []
    P = lambda t, s="body": Paragraph(mk(t), S[s])

    def tagged(text, style, entry):
        p = Paragraph(mk(text), S[style]); p._entry, p._text = entry, text; return p

    # title page
    story += [Spacer(1, 30), Paragraph(mk(K.TITLE), ParagraphStyle("t", parent=S["h1"], fontSize=18, leading=24)),
              Spacer(1, 6), Paragraph("<i>A Project Report submitted in partial fulfilment of the requirements for the "
                                      "award of the degree of</i>", S["c"]), Spacer(1, 10),
              Paragraph("<b>BACHELOR OF TECHNOLOGY</b>", ParagraphStyle("x", parent=S["c"], fontSize=14)),
              Paragraph("<i>in</i>", S["c"]),
              Paragraph("<b>COMPUTER SCIENCE AND ENGINEERING</b>", ParagraphStyle("x", parent=S["c"], fontSize=14)),
              Spacer(1, 24), Paragraph("<i>Submitted by</i>", S["c"]), Spacer(1, 6)]
    story += [Paragraph(f"<b>{n}  ({r})</b>", S["c"]) for n, r in K.STUDENTS]
    story += [Spacer(1, 20), Paragraph("<i>Under the guidance of</i>", S["c"]), Spacer(1, 4),
              Paragraph("<b>______________________</b>", S["c"]), Paragraph("(Designation)", S["c"]), Spacer(1, 50),
              Paragraph(f"<b>{K.DEPT}</b>", ParagraphStyle("x", parent=S["c"], fontSize=13)),
              Paragraph(f"<b>{K.COLLEGE}</b>", ParagraphStyle("x", parent=S["c"], fontSize=14, leading=20)),
              Paragraph(K.COLLEGE2, S["c"]), Paragraph(f"<b>{K.YEAR}</b>", S["c"]),
              NextPageTemplate("body"), PageBreak()]
    # certificate
    story += [Paragraph(f"<b>{K.COLLEGE}</b>", ParagraphStyle("x", parent=S["c"], fontSize=14)), Paragraph(K.COLLEGE2, S["c"]),
              Paragraph(f"<b>{K.DEPT}</b>", S["c"]), Spacer(1, 24), Paragraph("CERTIFICATE", S["h1"])]
    for chunk in K.CERTIFICATE:
        if chunk == "__STUDENTS__":
            story += [Paragraph(f"<b>{n}  ({r})</b>", S["c"]) for n, r in K.STUDENTS] + [Spacer(1, 8)]
        else:
            story.append(P(chunk))
    sig = Table([["______________________", "______________________"],
                 [Paragraph("<b>Project Guide</b>", S["c"]), Paragraph("<b>Head of the Department</b>", S["c"])]],
                colWidths=[TW / 2] * 2)
    sig.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("FONTNAME", (0, 0), (-1, -1), "TNR")]))
    story += [Spacer(1, 70), sig, Spacer(1, 50), P("External Examiner: ______________________"), PageBreak()]
    # declaration
    story += [Paragraph("DECLARATION", S["h1"]), P(K.DECLARATION), Spacer(1, 40)]
    dt = Table([[Paragraph(f"{n} ({r})", S["cell"]), "Signature: ________________"] for n, r in K.STUDENTS],
               colWidths=[TW * 0.55, TW * 0.45], rowHeights=30)
    dt.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "TNR"), ("FONTSIZE", (0, 0), (-1, -1), 11)]))
    story += [dt, Spacer(1, 20), P("Place: Tirupati"), P("Date:"), PageBreak()]
    story += [Paragraph("ACKNOWLEDGEMENT", S["h1"])] + [P(a) for a in K.ACK] + [PageBreak()]
    story += [Paragraph("ABSTRACT", S["h1"])] + [P(a) for a in K.ABSTRACT] + [PageBreak()]
    story += [Paragraph("TABLE OF CONTENTS", S["h1"]), toc, PageBreak()]
    story += [Paragraph("LIST OF FIGURES", S["h1"]), doc.lof, PageBreak()]
    story += [Paragraph("LIST OF TABLES", S["h1"]), doc.lot]

    def ptable(caption, header, rows, ratios):
        tot = sum(ratios); cw = [TW * r / tot for r in ratios]
        data = [[Paragraph(mk(h), S["cellb"]) for h in header]] + \
               [[Paragraph(mk(str(v)), S["cell"]) for v in r] for r in rows]
        t = Table(data, colWidths=cw, repeatRows=1, hAlign="CENTER")
        t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                               ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9E2F3")),
                               ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                               ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        cap = tagged(caption, "cap", "tab")
        return [KeepTogether([cap, t]) if len(rows) < 14 else cap, *([] if len(rows) < 14 else [t]), Spacer(1, 8)]

    def pfigure(f, caption, w):
        from PIL import Image as PI
        iw, ih = PI.open(K.OUT / f).size
        w = min(w * inch, TW); h = w * ih / iw
        if h > 6.6 * inch: h = 6.6 * inch; w = h * iw / ih
        return [KeepTogether([Image(str(K.OUT / f), width=w, height=h), tagged(caption, "cap", "fig")])]

    def pcode(text):
        return [Preformatted(clean(text, mono_cmap), S["code"], maxLineLength=102, newLineChars="    ")]

    ch = 0
    for b in K.B:
        k = b[0]
        if k == "h1":
            ch += 1
            story += [PageBreak(), Paragraph(f"CHAPTER {ch}", S["chap"]), tagged(b[1], "h1", "toc0")]
        elif k == "h2": story.append(tagged(b[1], "h2", "toc1"))
        elif k == "h3": story.append(P(b[1], "h3"))
        elif k == "p": story.append(P(b[1]))
        elif k == "bullets": story += [Paragraph(mk(t), S["bul"], bulletText="\u2022") for t in b[1]]
        elif k == "numbered": story += [Paragraph(mk(t), S["bul"], bulletText=f"{i}.") for i, t in enumerate(b[1], 1)]
        elif k == "table": story += ptable(*b[1:])
        elif k == "figure": story += pfigure(*b[1:])
        elif k == "code": story += pcode(b[1])
        elif k == "eq": story.append(P(b[1], "eq"))
    story += [PageBreak(), tagged("REFERENCES", "h1", "toc0")]
    story += [Paragraph(mk(f"[{i}] {r}"), S["ref"]) for i, r in enumerate(K.REFERENCES, 1)]
    story += [PageBreak(), tagged("APPENDIX A: SOURCE CODE", "h1", "toc0")]
    for h, f in K.APPENDIX:
        story += [tagged(h, "h2", "toc1")] + pcode(Path(f).read_text(encoding="utf-8"))
    doc.multiBuild(story)
    return Path(doc.filename)


if __name__ == "__main__":
    print("DOCX:", build_docx())
    print("PDF :", build_pdf())
