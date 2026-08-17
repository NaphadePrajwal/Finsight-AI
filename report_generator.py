import re
import io
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable,
    Table, TableStyle, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY


class ReportGenerator:

    SECTION_COLORS = {
        "document type":         colors.HexColor("#1a7f64"),
        "document introduction": colors.HexColor("#0d6efd"),
        "quick snapshot":        colors.HexColor("#e85d04"),
        "simple breakdown":      colors.HexColor("#7209b7"),
        "health check":          colors.HexColor("#2dc653"),
        "things to watch":       colors.HexColor("#d62828"),
        "overall verdict":       colors.HexColor("#1a7f64"),
    }

    def _get_styles(self):
        styles = getSampleStyleSheet()
        return {
            "title": ParagraphStyle("T", parent=styles["Title"], fontSize=24,
                                    textColor=colors.white, alignment=TA_CENTER,
                                    fontName="Helvetica-Bold"),
            "subtitle": ParagraphStyle("S", parent=styles["Normal"], fontSize=11,
                                       textColor=colors.HexColor("#3fb950"),
                                       alignment=TA_CENTER, fontName="Helvetica"),
            "section_heading": ParagraphStyle("SH", parent=styles["Heading1"],
                                              fontSize=12, textColor=colors.white,
                                              fontName="Helvetica-Bold", leftIndent=8),
            "body": ParagraphStyle("B", parent=styles["Normal"], fontSize=10,
                                   textColor=colors.HexColor("#24292f"), leading=16,
                                   fontName="Helvetica", alignment=TA_JUSTIFY,
                                   leftIndent=4, rightIndent=4, spaceAfter=4),
            "bullet": ParagraphStyle("BU", parent=styles["Normal"], fontSize=10,
                                     textColor=colors.HexColor("#24292f"), leading=15,
                                     fontName="Helvetica", leftIndent=16, spaceAfter=3),
            "meta_key": ParagraphStyle("MK", parent=styles["Normal"], fontSize=9,
                                       textColor=colors.HexColor("#57606a"),
                                       fontName="Helvetica-Bold"),
            "meta_val": ParagraphStyle("MV", parent=styles["Normal"], fontSize=9,
                                       textColor=colors.HexColor("#24292f"),
                                       fontName="Helvetica"),
            "footer": ParagraphStyle("F", parent=styles["Normal"], fontSize=8,
                                     textColor=colors.HexColor("#6e7681"),
                                     alignment=TA_CENTER, fontName="Helvetica"),
        }

    def _parse_sections(self, text):
        pattern = re.compile(r"##\s+(.*?)\n(.*?)(?=\n##\s+|\Z)", re.DOTALL)
        matches = pattern.findall(text)
        if not matches:
            return [{"title": "Analysis", "body": text.strip()}]
        return [{"title": t.strip(), "body": b.strip()} for t, b in matches]

    def _get_section_color(self, title):
        for key, color in self.SECTION_COLORS.items():
            if key in title.lower():
                return color
        return colors.HexColor("#1a7f64")

    def _render_body(self, body_text, styles):
        elements = []
        for line in body_text.split("\n"):
            line = line.strip()
            if not line:
                elements.append(Spacer(1, 3))
                continue
            line = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", line)
            line = re.sub(r"\*(.*?)\*",     r"<i>\1</i>", line)
            if line.startswith("|"):
                cells     = [c.strip() for c in line.strip("|").split("|")]
                clean     = "  ·  ".join(cells)
                elements.append(Paragraph(clean, styles["body"]))
            elif re.match(r"^[-•*]\s+", line):
                clean = re.sub(r"^[-•*]\s+", "", line)
                elements.append(Paragraph(f"• {clean}", styles["bullet"]))
            elif re.match(r"^###\s+", line):
                clean = re.sub(r"^###\s+", "", line)
                elements.append(Paragraph(f"<b>{clean}</b>", styles["body"]))
            else:
                elements.append(Paragraph(line, styles["body"]))
        return elements

    def generate_pdf(self, analysis_text: str, source_filename: str) -> bytes:
        buffer     = io.BytesIO()
        page_width = A4[0] - 36 * mm
        doc = SimpleDocTemplate(buffer, pagesize=A4,
                                rightMargin=18*mm, leftMargin=18*mm,
                                topMargin=20*mm,  bottomMargin=20*mm)
        styles = self._get_styles()
        story  = []

        # Header
        for text, style_key, top, bot in [
            ("FinSight AI",                          "title",    18, 4),
            ("Simplified Financial Document Report", "subtitle",  0, 18),
        ]:
            story.append(Table(
                [[Paragraph(text, styles[style_key])]],
                colWidths=[page_width],
                style=[
                    ("BACKGROUND",    (0,0),(-1,-1), colors.HexColor("#0d1117")),
                    ("TOPPADDING",    (0,0),(-1,-1), top),
                    ("BOTTOMPADDING", (0,0),(-1,-1), bot),
                    ("LEFTPADDING",   (0,0),(-1,-1), 0),
                    ("RIGHTPADDING",  (0,0),(-1,-1), 0),
                ]
            ))

        story.append(Spacer(1, 6*mm))

        # Meta table
        meta_rows = [
            [Paragraph("Source File",   styles["meta_key"]),
             Paragraph(source_filename, styles["meta_val"])],
            [Paragraph("Generated On",  styles["meta_key"]),
             Paragraph(datetime.now().strftime("%B %d, %Y at %I:%M %p"),
                       styles["meta_val"])],
            [Paragraph("AI Model",      styles["meta_key"]),
             Paragraph("LLaMA 3.3 70B via Groq", styles["meta_val"])],
            [Paragraph("Purpose",       styles["meta_key"]),
             Paragraph("Simplified explanation for easy understanding",
                       styles["meta_val"])],
        ]
        meta_table = Table(meta_rows, colWidths=[48*mm, page_width - 48*mm])
        meta_table.setStyle(TableStyle([
            ("BACKGROUND", (0,0),(0,-1), colors.HexColor("#f6f8fa")),
            ("BACKGROUND", (1,0),(1,-1), colors.white),
            ("TOPPADDING",    (0,0),(-1,-1), 6),
            ("BOTTOMPADDING", (0,0),(-1,-1), 6),
            ("LEFTPADDING",   (0,0),(-1,-1), 10),
            ("GRID", (0,0),(-1,-1), 0.5, colors.HexColor("#d0d7de")),
        ]))
        story.append(meta_table)
        story.append(Spacer(1, 8*mm))
        story.append(HRFlowable(width="100%", thickness=2,
                                color=colors.HexColor("#1a7f64"), spaceAfter=6*mm))

        # Sections
        for sec in self._parse_sections(analysis_text):
            sec_color     = self._get_section_color(sec["title"])
            heading_style = ParagraphStyle("DH", parent=styles["section_heading"],
                                           textColor=colors.white)
            heading_table = Table(
                [[Paragraph(sec["title"].upper(), heading_style)]],
                colWidths=[page_width]
            )
            heading_table.setStyle(TableStyle([
                ("BACKGROUND",    (0,0),(-1,-1), sec_color),
                ("TOPPADDING",    (0,0),(-1,-1), 10),
                ("BOTTOMPADDING", (0,0),(-1,-1), 10),
                ("LEFTPADDING",   (0,0),(-1,-1), 12),
                ("RIGHTPADDING",  (0,0),(-1,-1), 12),
            ]))

            body_els = self._render_body(sec["body"], styles)
            if body_els:
                content_table = Table([[el] for el in body_els],
                                      colWidths=[page_width])
                content_table.setStyle(TableStyle([
                    ("BACKGROUND",    (0,0),(-1,-1), colors.HexColor("#f6f8fa")),
                    ("TOPPADDING",    (0,0),(-1,-1), 3),
                    ("BOTTOMPADDING", (0,0),(-1,-1), 3),
                    ("LEFTPADDING",   (0,0),(-1,-1), 12),
                    ("RIGHTPADDING",  (0,0),(-1,-1), 12),
                    ("LINEAFTER",     (0,0),(0,-1),  3, sec_color),
                ]))
                story.append(KeepTogether([
                    heading_table, Spacer(1, 1*mm), content_table
                ]))
            story.append(Spacer(1, 5*mm))

        # Footer
        story.append(HRFlowable(width="100%", thickness=0.5,
                                color=colors.HexColor("#d0d7de"), spaceBefore=4*mm))
        story.append(Spacer(1, 3*mm))
        story.append(Paragraph(
            "Generated by FinSight AI · LLaMA 3.3 70B via Groq · "
            "For informational purposes only. Not financial advice.",
            styles["footer"]
        ))

        doc.build(story)
        buffer.seek(0)
        return buffer.read()
