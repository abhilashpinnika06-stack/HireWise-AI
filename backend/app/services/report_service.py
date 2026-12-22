from __future__ import annotations

import csv
import io
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


NAVY = colors.HexColor("#0F2744")
SLATE = colors.HexColor("#475569")
LIGHT_BG = colors.HexColor("#F1F5F9")
BORDER = colors.HexColor("#CBD5E1")


def generate_csv_report(report_type: str, rows: list[dict[str, Any]]) -> str:
    output = io.StringIO()
    if not rows:
        output.write(f"report_type,message\n{report_type},No records available\n")
        return output.getvalue()
    fieldnames = list(rows[0].keys())
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        clean_row = {
            k: (", ".join(str(x) for x in v) if isinstance(v, list) else v)
            for k, v in row.items()
        }
        writer.writerow(clean_row)
    return output.getvalue()


def generate_pdf_report(title: str, subtitle: str, sections: list[tuple[str, list[str]]], table_data: list[list[str]] | None = None) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title=title,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("HWTitle", parent=styles["Title"], textColor=NAVY, fontSize=18, leading=22, alignment=0)
    sub_style = ParagraphStyle("HWSub", parent=styles["Normal"], textColor=SLATE, fontSize=10, leading=14)
    h2_style = ParagraphStyle("HWH2", parent=styles["Heading2"], textColor=NAVY, fontSize=12.5, spaceBefore=12, spaceAfter=4)
    body_style = ParagraphStyle("HWBody", parent=styles["Normal"], textColor=colors.HexColor("#1E293B"), fontSize=9.5, leading=14)
    disclaimer_style = ParagraphStyle("HWDisc", parent=styles["Normal"], textColor=SLATE, fontSize=8, leading=11)

    story = [
        Paragraph("HIREWISE AI — Smarter Recruitment. Better Decisions.", sub_style),
        Spacer(1, 4),
        Paragraph(title, title_style),
        Paragraph(subtitle, sub_style),
        Spacer(1, 14),
    ]

    if table_data:
        tbl = Table(table_data, repeatRows=1)
        tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(tbl)
        story.append(Spacer(1, 12))

    for heading, items in sections:
        story.append(Paragraph(heading, h2_style))
        for item in items:
            safe = str(item).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            story.append(Paragraph(f"• {safe}", body_style))

    story.append(Spacer(1, 18))
    story.append(
        Paragraph(
            "Responsible AI Notice: This report is generated to assist human recruiters with explainable, "
            "job-related screening evidence. Sensitive attributes are excluded from scoring, and this tool does "
            "not guarantee unbiased outcomes. Final hiring decisions must always remain with human recruiters.",
            disclaimer_style,
        )
    )

    doc.build(story)
    return buf.getvalue()
