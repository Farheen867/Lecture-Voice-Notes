from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether
)

def _paragraphs(text, style):
    output = []
    for line in (text or "").splitlines():
        clean = escape(line.strip())
        if not clean:
            output.append(Spacer(1, 3))
        elif line.lstrip().startswith("### "):
            output.append(Paragraph(escape(line.strip()[4:]), style["Heading2"]))
        elif line.lstrip().startswith("## "):
            output.append(Paragraph(escape(line.strip()[3:]), style["Heading2"]))
        elif line.lstrip().startswith("# "):
            output.append(Paragraph(escape(line.strip()[2:]), style["Heading1"]))
        elif line.lstrip().startswith(("- ", "* ")):
            output.append(Paragraph("• " + escape(line.strip()[2:]), style["BodyText"]))
        else:
            output.append(Paragraph(clean, style["BodyText"]))
    return output

def create_lecture_pdf(lecture):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=18*mm, leftMargin=18*mm,
        topMargin=18*mm, bottomMargin=18*mm,
        title=lecture.get("title", "Lecture Notes"),
        author="Lecture Voice Notes AI",
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="AppTitle", parent=styles["Title"],
        textColor=colors.HexColor("#243b63"), alignment=TA_LEFT,
        fontSize=22, leading=27, spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        name="SectionHeading", parent=styles["Heading1"],
        textColor=colors.HexColor("#244b83"), fontSize=16,
        leading=20, spaceBefore=12, spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        name="SubHeading", parent=styles["Heading2"],
        textColor=colors.HexColor("#365d91"), fontSize=12,
        leading=15, spaceBefore=8, spaceAfter=5,
    ))
    styles["BodyText"].leading = 14
    styles["BodyText"].spaceAfter = 5

    story = [
        Paragraph("Lecture Voice Notes AI", styles["AppTitle"]),
        Paragraph(escape(lecture.get("title", "Lecture")), styles["Heading2"]),
        Paragraph("Generated: " + escape(lecture.get("date", "")), styles["Italic"]),
        Spacer(1, 12),
    ]

    sections = [
        ("Summary", lecture.get("summary", "")),
        ("Structured Notes", lecture.get("notes", "")),
        ("Study Recommendations", lecture.get("recommendations", "")),
        ("Revision Questions", lecture.get("quiz", "")),
        ("Full Transcript", lecture.get("transcript", "")),
    ]
    for heading, content in sections:
        story.append(Paragraph(heading, styles["SectionHeading"]))
        story.extend(_paragraphs(content, styles))
        story.append(Spacer(1, 8))

    def footer(canvas, document):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#d5deea"))
        canvas.line(18*mm, 13*mm, A4[0]-18*mm, 13*mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748b"))
        canvas.drawString(18*mm, 8*mm, "Lecture Voice Notes AI")
        canvas.drawRightString(A4[0]-18*mm, 8*mm, f"Page {document.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return buffer.getvalue()
