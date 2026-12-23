#!/usr/bin/env python3
"""Builds the phone-sized PDF of the standard from the Markdown.

The standard is the single source (P9: one fact, one place). This script
turns it into docs/Doc_First_Engineering_Standard_v<version>.pdf.
Run it from the repository root after changing the standard:

    python3 scripts/build-pdf.py

Requires reportlab and the DejaVu fonts.
"""
import re
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor, white
from reportlab.lib.fonts import addMapping
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, NextPageTemplate, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle, XPreformatted)

ROOT = Path(__file__).resolve().parent.parent
STANDARD = ROOT / "plugins/doc-first-engineering/skills/doc-first-engineering/references/standard.md"
FONTS = "/usr/share/fonts/truetype/dejavu/"

for name, file in [("Sans", "DejaVuSans"), ("Sans-B", "DejaVuSans-Bold"), ("Sans-I", "DejaVuSans-Oblique"),
                   ("Sans-BI", "DejaVuSans-BoldOblique"), ("Mono", "DejaVuSansMono")]:
    pdfmetrics.registerFont(TTFont(name, FONTS + file + ".ttf"))
addMapping("Sans", 0, 0, "Sans"); addMapping("Sans", 1, 0, "Sans-B")
addMapping("Sans", 0, 1, "Sans-I"); addMapping("Sans", 1, 1, "Sans-BI")

INK = HexColor("#1B1F2A"); MUTED = HexColor("#5B6475"); ACCENT = HexColor("#2F5BEA"); SOFT = HexColor("#EEF2FD")
LINE = HexColor("#D5DBE8"); CODEBG = HexColor("#F4F5F8"); WARN = HexColor("#FFF6E5"); WARNLINE = HexColor("#E8A33D")

W, H = 300, 533          # phone-shaped page, in points
ML = MR = 20
CW = W - ML - MR

body = ParagraphStyle("body", fontName="Sans", fontSize=10.3, leading=14.8, textColor=INK, spaceAfter=7)
h1 = ParagraphStyle("h1", fontName="Sans-B", fontSize=16.5, leading=20.5, textColor=INK, spaceAfter=9)
kick = ParagraphStyle("kick", fontName="Sans-B", fontSize=8, leading=11, textColor=ACCENT, spaceAfter=2)
h3 = ParagraphStyle("h3", fontName="Sans-B", fontSize=11, leading=14.5, textColor=ACCENT, spaceBefore=7, spaceAfter=4)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=13, bulletIndent=1, spaceAfter=4)
cell = ParagraphStyle("cell", parent=body, fontSize=8.8, leading=12, spaceAfter=0)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Sans-B")
code = ParagraphStyle("code", fontName="Mono", fontSize=7.6, leading=10.4, textColor=INK)
callout = ParagraphStyle("callout", parent=body, spaceAfter=3)
motto = ParagraphStyle("motto", fontName="Sans-B", fontSize=14, leading=19, textColor=white)
card_title = ParagraphStyle("card_title", parent=body, fontName="Sans-B", spaceAfter=2)
card_line = ParagraphStyle("card_line", parent=body, fontSize=9.3, leading=12.8, spaceAfter=1.5)
MAX_CODE_CHARS = int((CW - 16) / (7.6 * 0.602))


def inline(text):
    out = []
    for part in re.split(r"(`[^`]+`)", escape(text)):
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            out.append(f"<font face='Mono' size='8.6' color='#2B3550'>{part[1:-1]}</font>")
        else:
            part = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", part)
            part = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", part)
            part = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", part)
            out.append(part)
    return "".join(out)


def box(flowable, bg=SOFT, line=ACCENT, dark=False):
    t = Table([[flowable]], colWidths=[CW])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 4 if dark else 3, line),
        ("LEFTPADDING", (0, 0), (-1, -1), 12 if dark else 10), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 12 if dark else 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 12 if dark else 6)]))
    return t


def code_blocks(lines):
    wrapped = []
    for line in lines:
        if len(line) <= MAX_CODE_CHARS:
            wrapped.append(line)
            continue
        indent = len(line) - len(line.lstrip())
        parts = textwrap.wrap(line.strip(), MAX_CODE_CHARS - indent, break_long_words=True, break_on_hyphens=False)
        wrapped.append(" " * indent + parts[0])
        rest = " ".join(parts[1:])
        if rest:
            wrapped += [" " * (indent + 2) + p for p in
                        textwrap.wrap(rest, MAX_CODE_CHARS - indent - 2, break_long_words=True, break_on_hyphens=False)]
    out = []
    for i in range(0, len(wrapped), 38):
        t = Table([[XPreformatted(escape("\n".join(wrapped[i:i + 38])), code)]], colWidths=[CW])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), CODEBG), ("BOX", (0, 0), (-1, -1), .5, LINE),
            ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
        out += [t, Spacer(1, 4)]
    return out


def cards(rows):
    head, out = rows[0], []
    for r in rows[1:]:
        items = [Paragraph(inline(r[0]), card_title)]
        for h, c in zip(head[1:], r[1:]):
            items.append(Paragraph(f"<font color='#5B6475'>{escape(h)}:</font> " + inline(c), card_line))
        t = Table([[items]], colWidths=[CW])
        t.setStyle(TableStyle([("LINEBEFORE", (0, 0), (0, -1), 2, ACCENT), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                               ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 2)]))
        out += [t, Spacer(1, 7)]
    return out


def table(rows):
    if len(rows[0]) >= 3 or rows[0][0] == "Documentation":
        return cards(rows)
    widths = [0.27, 0.73] if rows[0][0] == "Date" else [0.36, 0.64]
    data = [[Paragraph(inline(c), cellb if (i == 0 or j == 0) else cell) for j, c in enumerate(r)]
            for i, r in enumerate(rows)]
    t = Table(data, colWidths=[CW * w for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), .5, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("BACKGROUND", (0, 0), (-1, 0), SOFT), ("LINEBELOW", (0, 0), (-1, 0), 1, ACCENT)]))
    return [t, Spacer(1, 9)]


src = STANDARD.read_text(encoding="utf-8")
lines = src.split("\n")
version = re.search(r"\*\*Version ([\d.]+)\*\*", src).group(1)
author_line = re.search(r"^\*\*Author:\*\* (.+)$", src, re.M).group(1)
author, _, role = author_line.partition(", ")
title = lines[0][2:]
issued = re.search(r"\*\*Version [\d.]+\*\* · \*\*([^*]+)\*\*", src).group(1)
subtitle = re.search(r"^\*([^*].*)\*$", src, re.M).group(1)
out_path = ROOT / "docs" / f"Doc_First_Engineering_Standard_v{version}.pdf"


def cover_style(**kw):
    return ParagraphStyle("cover", **kw)


story = [
    Paragraph(f"STANDARD · VERSION {version} · {issued.upper()}",
              cover_style(fontName="Sans-B", fontSize=8.5, leading=12, textColor=HexColor("#8FA8FF"))),
    Paragraph(title.replace("Engineering Standard", "Engineering<br/>Standard"),
              cover_style(fontName="Sans-B", fontSize=24, leading=28, textColor=white, spaceBefore=8, spaceAfter=12)),
    Paragraph(subtitle, cover_style(fontName="Sans", fontSize=11, leading=15.5, textColor=HexColor("#C9D0DE"))),
    Paragraph(escape(author) + (f"<br/><font name='Sans' size='9' color='#8A93A6'>{escape(role)}</font>" if role else ""),
              cover_style(fontName="Sans-B", fontSize=11, leading=15, textColor=white, spaceBefore=18)),
    NextPageTemplate("main"), PageBreak(),
]

i = lines.index("---") + 1
para, first_h2 = [], True


def flush():
    if para:
        story.append(Paragraph(inline(" ".join(para)), body))
        para.clear()


while i < len(lines):
    line = lines[i]
    if line.startswith("```"):
        flush()
        j, buf = i + 1, []
        while not lines[j].startswith("```"):
            buf.append(lines[j]); j += 1
        story += code_blocks(buf) + [Spacer(1, 5)]
        i = j + 1
        continue
    if line.strip() == "---":
        flush(); i += 1; continue
    if line.startswith("## ") or line.startswith("# Appendix"):
        flush()
        text = line.lstrip("#").strip()
        m = re.match(r"(Section (\d+)|Appendix (\w)): (.*)", text)
        if not first_h2:
            if text.startswith("Appendix") or text.startswith("Section 01"):
                story.append(PageBreak())
            else:
                story += [CondPageBreak(230), Spacer(1, 16)]
        first_h2 = False
        if m:
            story.append(Paragraph(f"SECTION {m.group(2)}" if m.group(2) else f"APPENDIX {m.group(3)}", kick))
            story.append(Paragraph(inline(m.group(4)), h1))
        else:
            story.append(Paragraph(inline(text), h1))
        i += 1
        continue
    if line.startswith("### "):
        flush(); story += [CondPageBreak(110), Paragraph(inline(line[4:]), h3)]; i += 1; continue
    if line.startswith("# "):
        flush(); i += 1; continue
    if line.startswith("|"):
        flush()
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            if not re.match(r"^\|[-| ]+\|$", lines[i]):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
            i += 1
        story += table(rows)
        continue
    if line.startswith(">"):
        flush()
        buf = []
        while i < len(lines) and lines[i].startswith(">"):
            buf.append(lines[i][1:].strip()); i += 1
        text = " ".join(buf)
        if text.startswith("**We cannot see"):
            story.append(box(Paragraph("We cannot see the future,<br/>but we can prepare for it.", motto),
                             bg=INK, line=ACCENT, dark=True))
        elif "**Proactive:**" in text:
            a, b = text.split("**Proactive:**")
            story.append(box(Paragraph(inline(a.strip()) + "<br/>" + inline("**Proactive:**" + b), callout)))
        elif text.startswith("**Limit."):
            story.append(box(Paragraph(inline(text), callout), bg=WARN, line=WARNLINE))
        else:
            story.append(box(Paragraph(inline(text), callout)))
        story.append(Spacer(1, 9))
        continue
    m = re.match(r"^(\s*)(- |\d+\. )(.*)", line)
    if m:
        flush()
        while i < len(lines):
            m = re.match(r"^(\s*)(- |\d+\. )(.*)", lines[i])
            if not m:
                break
            story.append(Paragraph(inline(m.group(3)), bullet, bulletText="•" if m.group(2) == "- " else m.group(2).strip()))
            i += 1
        story.append(Spacer(1, 3))
        continue
    if not line.strip():
        flush(); i += 1; continue
    if para and line.startswith("*In practice"):
        flush()
    para.append(line.strip())
    i += 1
flush()


def on_page(c, doc):
    c.saveState()
    c.setStrokeColor(LINE); c.setLineWidth(.5); c.line(ML, 24, W - MR, 24)
    c.setFont("Sans", 7); c.setFillColor(MUTED)
    c.drawString(ML, 13, f"Doc-First Engineering Standard · v{version} · {author}")
    c.drawRightString(W - MR, 13, str(doc.page))
    c.restoreState()


def on_cover(c, doc):
    c.saveState()
    c.setFillColor(INK); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(ACCENT); c.rect(0, H - 6, W, 6, fill=1, stroke=0)
    for k, label in enumerate(["Human", "Documentation", "LLM", "Programming language", "Assembly", "Binary"]):
        c.setFillColor(ACCENT if k == 0 else HexColor("#2A3142"))
        c.roundRect(ML, 150 - k * 19, 220 - k * 22, 15, 3, fill=1, stroke=0)
        c.setFillColor(white); c.setFont("Sans-B" if k < 2 else "Sans", 7.5)
        c.drawString(ML + 7, 154.5 - k * 19, label)
    c.restoreState()


doc = BaseDocTemplate(str(out_path), pagesize=(W, H), title=f"{title} v{version}", author=author,
                      subject="Humans, LLMs and the future of software work")
doc.addPageTemplates([
    PageTemplate("cover", [Frame(ML, 200, CW, H - 250, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)],
                 onPage=on_cover),
    PageTemplate("main", [Frame(ML, 32, CW, H - 60, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)],
                 onPage=on_page),
])
doc.build(story)
print(f"Built {out_path.relative_to(ROOT)}")
