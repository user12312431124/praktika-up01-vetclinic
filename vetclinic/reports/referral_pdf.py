"""Направление на анализ (.pdf)."""
from __future__ import annotations

import os
from datetime import datetime
from typing import Optional

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from config import EXPORTS_DIR
from data.repository import repo


def _register_font() -> str:
    candidates = [
        r"C:\Windows\Fonts\times.ttf",
        r"C:\Windows\Fonts\times.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\Arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont("AppFont", path))
                return "AppFont"
            except Exception:
                continue
    return "Helvetica"


def generate_analysis_referral(pet_id: int, analysis: str = "Общий анализ крови",
                               doctor_name: str = "Смирнова Е.В.",
                               output_path: Optional[str] = None) -> str:
    pet = repo.get_pet(pet_id)
    if not pet:
        raise ValueError(f"Питомец id={pet_id} не найден")

    font = _register_font()
    if not output_path:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(EXPORTS_DIR, f"referral_{pet_id}_{stamp}.pdf")

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleRu",
        parent=styles["Title"],
        fontName=font,
        fontSize=16,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#1F4E79"),
        spaceAfter=12,
    )
    normal = ParagraphStyle(
        "NormalRu",
        parent=styles["Normal"],
        fontName=font,
        fontSize=11,
        leading=16,
        alignment=TA_LEFT,
    )

    story = [
        Paragraph("ВЕТЕРИНАРНАЯ КЛИНИКА", title_style),
        Paragraph("НАПРАВЛЕНИЕ НА АНАЛИЗ", title_style),
        Spacer(1, 8),
    ]

    data = [
        ["Дата", datetime.now().strftime("%d.%m.%Y")],
        ["Владелец", pet.get("owner_name") or ""],
        ["Телефон", pet.get("owner_phone") or ""],
        ["Питомец", pet.get("name") or ""],
        ["Вид / порода", f"{pet.get('species') or ''} / {pet.get('breed') or ''}"],
        ["Пол", pet.get("gender") or ""],
        ["Дата рождения", pet.get("birth_date") or ""],
        ["Назначаемый анализ", analysis],
        ["Врач", doctor_name],
    ]
    table = Table(data, colWidths=[55 * mm, 110 * mm])
    table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), font),
                ("FONTSIZE", (0, 0), (-1, -1), 11),
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#D6E3F0")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#2E75B6")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 20))
    story.append(Paragraph("Подпись врача: ____________________", normal))
    story.append(Spacer(1, 10))
    story.append(Paragraph("М.П.", normal))

    doc.build(story)
    return output_path
