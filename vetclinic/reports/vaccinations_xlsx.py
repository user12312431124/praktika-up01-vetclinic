"""График прививок в формате .xlsx."""
from __future__ import annotations

import os
from datetime import datetime
from typing import Optional

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from config import EXPORTS_DIR
from data.repository import repo


def generate_vaccination_schedule(pet_id: Optional[int] = None, output_path: Optional[str] = None) -> str:
    vaccs = repo.list_vaccinations(pet_id=pet_id)
    wb = Workbook()
    ws = wb.active
    ws.title = "График прививок"

    headers = [
        "ID",
        "Питомец",
        "Вакцина",
        "Дата прививки",
        "Следующая прививка",
        "Серия",
        "Стоимость, ₽",
        "Оплачено",
    ]
    header_fill = PatternFill("solid", fgColor="2E75B6")
    header_font = Font(bold=True, color="FFFFFF")
    thin = Border(
        left=Side(style="thin", color="B0B0B0"),
        right=Side(style="thin", color="B0B0B0"),
        top=Side(style="thin", color="B0B0B0"),
        bottom=Side(style="thin", color="B0B0B0"),
    )

    for col, title in enumerate(headers, 1):
        cell = ws.cell(1, col, title)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")
        cell.border = thin

    for row_idx, v in enumerate(vaccs, 2):
        values = [
            v.get("vaccination_id"),
            v.get("pet_name"),
            v.get("vaccine_name"),
            v.get("vaccination_date"),
            v.get("next_due_date"),
            v.get("batch_number"),
            float(v.get("price") or 0),
            "Да" if v.get("paid") else "Нет",
        ]
        for col, value in enumerate(values, 1):
            cell = ws.cell(row_idx, col, value)
            cell.border = thin
            cell.alignment = Alignment(vertical="center")

    widths = [8, 16, 22, 16, 18, 14, 14, 12]
    for i, width in enumerate(widths, 1):
        ws.column_dimensions[chr(64 + i)].width = width

    # Лист расчётов
    bill_ws = wb.create_sheet("Расчёт")
    bill_headers = [
        "Питомец",
        "Владелец",
        "Приёмы",
        "Вакцинации",
        "Итого",
        "К оплате",
    ]
    for col, title in enumerate(bill_headers, 1):
        cell = bill_ws.cell(1, col, title)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = thin

    billing = repo.get_pet_billing(pet_id)
    for row_idx, b in enumerate(billing, 2):
        values = [
            b.get("pet_name"),
            b.get("owner_name"),
            float(b.get("appointments_total") or 0),
            float(b.get("vaccinations_total") or 0),
            float(b.get("grand_total") or 0),
            float(b.get("unpaid_total") or 0),
        ]
        for col, value in enumerate(values, 1):
            cell = bill_ws.cell(row_idx, col, value)
            cell.border = thin

    for i, width in enumerate([16, 20, 12, 14, 12, 12], 1):
        bill_ws.column_dimensions[chr(64 + i)].width = width

    if not output_path:
        suffix = f"pet_{pet_id}" if pet_id else "all"
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(EXPORTS_DIR, f"vaccinations_{suffix}_{stamp}.xlsx")

    wb.save(output_path)
    return output_path
