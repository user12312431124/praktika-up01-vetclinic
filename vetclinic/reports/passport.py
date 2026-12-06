"""Формирование международного ветеринарного паспорта питомца (.docx)."""
from __future__ import annotations

import os
from datetime import datetime
from typing import Optional

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn, nsmap
from docx.shared import Cm, Pt, RGBColor, Twips

from config import ASSETS_DIR, EXPORTS_DIR
from data.repository import repo


BLUE = RGBColor(0x1F, 0x4E, 0x79)
DARK = RGBColor(0x1A, 0x1A, 0x1A)
GRAY = RGBColor(0x55, 0x55, 0x55)


def _set_run_font(run, size=10, bold=False, italic=False, color=DARK, name="Times New Roman"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color


def _set_cell_border(cell, **kwargs):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_borders = tc_pr.first_child_found_in("w:tcBorders")
    if tc_borders is None:
        tc_borders = OxmlElement("w:tcBorders")
        tc_pr.append(tc_borders)
    for edge, attrs in kwargs.items():
        element = OxmlElement(f"w:{edge}")
        for key, value in attrs.items():
            element.set(qn(f"w:{key}"), str(value))
        tc_borders.append(element)


def _shade_cell(cell, fill: str):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:val"), "clear")
    tc_pr.append(shd)


def _set_table_borders(table, color="1F4E79", size="24"):
    tbl = table._tbl
    tbl_pr = tbl.tblPr if tbl.tblPr is not None else OxmlElement("w:tblPr")
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), size)
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)


def _clear_paragraph(paragraph):
    p = paragraph._p
    for child in list(p):
        if child.tag == qn("w:r"):
            p.remove(child)


def _add_label_value_row(table, label_lines: list[str], value: str, row_idx: int):
    cell_l = table.rows[row_idx].cells[0]
    cell_r = table.rows[row_idx].cells[1]
    _clear_paragraph(cell_l.paragraphs[0])
    p = cell_l.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    for i, line in enumerate(label_lines):
        if i:
            p.add_run().add_break()
        run = p.add_run(line)
        _set_run_font(run, size=8, color=GRAY, italic=False)

    _clear_paragraph(cell_r.paragraphs[0])
    p2 = cell_r.paragraphs[0]
    p2.paragraph_format.space_before = Pt(4)
    p2.paragraph_format.space_after = Pt(2)
    val = value if value else "________________"
    run2 = p2.add_run(val)
    _set_run_font(run2, size=12, italic=True, color=DARK)
    # нижняя линия под значением
    pPr = p2._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "000000")
    pBdr.append(bottom)
    pPr.append(pBdr)


def _section_title(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    _set_run_font(run, size=12, bold=True, color=BLUE)


def _gender_symbol(gender: Optional[str]) -> str:
    if not gender:
        return ""
    g = gender.lower()
    if "самк" in g or "жен" in g or g in ("f", "female", "♀"):
        return "♀"
    if "самц" in g or "муж" in g or g in ("m", "male", "♂"):
        return "♂"
    return gender


def _fmt_date(value) -> str:
    if not value:
        return ""
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value).strftime("%d.%m.%Y")
        except ValueError:
            return value
    return value.strftime("%d.%m.%Y")


def generate_pet_passport(pet_id: int, output_path: Optional[str] = None) -> str:
    pet = repo.get_pet(pet_id)
    if not pet:
        raise ValueError(f"Питомец id={pet_id} не найден")

    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(1.5)
    section.right_margin = Cm(1.5)
    section.top_margin = Cm(1.2)
    section.bottom_margin = Cm(1.5)

    # Внешняя рамка через одноячеистую таблицу
    frame = doc.add_table(rows=1, cols=1)
    frame.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(frame, color="2E75B6", size="48")
    outer = frame.cell(0, 0)
    outer.width = Cm(18)

    # Логотип / заголовок
    title = outer.paragraphs[0]
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(8)
    logo_path = os.path.join(ASSETS_DIR, "passport_template.png")
    # Не вставляем весь шаблон-скрин, рисуем свой заголовок в стиле паспорта
    run = title.add_run("⚕ VET")
    _set_run_font(run, size=22, bold=True, color=BLUE)

    p = outer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    for line, size in [
        ("МЕЖДУНАРОДНЫЙ ВЕТЕРИНАРНЫЙ ПАСПОРТ", 11),
        ("INTERNATIONAL VETERINARY PASSPORT", 9),
        ("PASSEPORT VÉTÉRINAIRE INTERNATIONAL", 8),
        ("INTERNATIONALER TIERARZTLICHER AUSWEIS", 8),
    ]:
        r = p.add_run(line)
        _set_run_font(r, size=size, bold=(size >= 11), color=BLUE)
        r.add_break()

    # ----- OWNER -----
    owner_title = outer.add_paragraph()
    owner_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    owner_title.paragraph_format.space_before = Pt(8)
    r = owner_title.add_run("ВЛАДЕЛЕЦ / OWNER / PROPRIÉTAIRE / TIERHALTER")
    _set_run_font(r, size=11, bold=True, color=BLUE)

    owner_table = outer.add_table(rows=3, cols=2)
    owner_table.autofit = True
    owner_table.columns[0].width = Cm(7)
    owner_table.columns[1].width = Cm(10)
    for row in owner_table.rows:
        for cell in row.cells:
            _set_cell_border(
                cell,
                top={"val": "nil"},
                left={"val": "nil"},
                bottom={"val": "nil"},
                right={"val": "nil"},
            )

    _add_label_value_row(
        owner_table,
        ["Имя и фамилия / Name and Surname", "Nom et Prénom / Name und Vorname"],
        pet.get("owner_name") or "",
        0,
    )
    _add_label_value_row(
        owner_table,
        ["Адрес / Address / Adresse / Adresse"],
        pet.get("owner_address") or "",
        1,
    )
    _add_label_value_row(
        owner_table,
        ["Телефон / Telephone / Téléphone / Telefon"],
        pet.get("owner_phone") or "",
        2,
    )

    # ----- DESCRIPTION -----
    desc_title = outer.add_paragraph()
    desc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    desc_title.paragraph_format.space_before = Pt(12)
    r = desc_title.add_run("ОПИСАНИЕ / DESCRIPTION / DESCRIPTION / BESCHREIBUNG")
    _set_run_font(r, size=11, bold=True, color=BLUE)

    desc = outer.add_table(rows=8, cols=2)
    desc.columns[0].width = Cm(7)
    desc.columns[1].width = Cm(10)
    for row in desc.rows:
        for cell in row.cells:
            _set_cell_border(
                cell,
                top={"val": "nil"},
                left={"val": "nil"},
                bottom={"val": "nil"},
                right={"val": "nil"},
            )

    fields = [
        (["Кличка / Name / Nom / Name"], pet.get("name") or ""),
        (["Дата рождения / Date of birth", "Date de naissance / Geburtsdatum"], _fmt_date(pet.get("birth_date"))),
        (["Вид / Kind / Espèce / Art"], pet.get("species") or ""),
        (["Пол / Sex / Sexe / Geschlecht"], _gender_symbol(pet.get("gender"))),
        (["Порода / Breed / Race / Rasse"], pet.get("breed") or ""),
        (["Окрас шерсти / Colour", "Couleur / Farbe"], pet.get("color") or ""),
        (
            ["Вид шерсти и отметины / Особые приметы", "Coat type and marking / Distinguishing marks"],
            pet.get("coat_marks") or "",
        ),
        (["Клеймо / Stamp / Tatouage / Brandzeichen"], pet.get("stamp") or pet.get("chip_number") or ""),
    ]
    for idx, (labels, value) in enumerate(fields):
        _add_label_value_row(desc, labels, value, idx)

    # Страница 2: прививки и расчёт
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("ИСТОРИЯ ПРИВИВОК / VACCINATION RECORD")
    _set_run_font(r, size=14, bold=True, color=BLUE)

    vaccs = repo.list_vaccinations(pet_id=pet_id)
    vtable = doc.add_table(rows=1, cols=5)
    vtable.style = "Table Grid"
    headers = ["Дата", "Вакцина", "Серия", "След. прививка", "Стоимость, ₽"]
    for i, h in enumerate(headers):
        cell = vtable.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        _set_run_font(run, size=10, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        _shade_cell(cell, "2E75B6")

    for v in vaccs:
        row = vtable.add_row().cells
        values = [
            _fmt_date(v.get("vaccination_date")),
            v.get("vaccine_name") or "",
            v.get("batch_number") or "",
            _fmt_date(v.get("next_due_date")),
            f"{float(v.get('price') or 0):.2f}",
        ]
        for i, val in enumerate(values):
            row[i].text = ""
            run = row[i].paragraphs[0].add_run(val)
            _set_run_font(run, size=10)

    if not vaccs:
        row = vtable.add_row().cells
        row[0].merge(row[4])
        run = row[0].paragraphs[0].add_run("Прививки не зарегистрированы")
        _set_run_font(run, size=10, italic=True, color=GRAY)

    billing = repo.get_pet_billing(pet_id)
    bill = billing[0] if billing else {}

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    r = p.add_run("РАСЧЁТ СТОИМОСТИ УСЛУГ")
    _set_run_font(r, size=12, bold=True, color=BLUE)

    btable = doc.add_table(rows=4, cols=2)
    btable.style = "Table Grid"
    rows_data = [
        ("Приёмы (всего)", f"{float(bill.get('appointments_total') or 0):.2f} ₽"),
        ("Вакцинации (всего)", f"{float(bill.get('vaccinations_total') or 0):.2f} ₽"),
        ("Итого", f"{float(bill.get('grand_total') or 0):.2f} ₽"),
        ("К оплате", f"{float(bill.get('unpaid_total') or 0):.2f} ₽"),
    ]
    for i, (label, value) in enumerate(rows_data):
        btable.rows[i].cells[0].text = ""
        btable.rows[i].cells[1].text = ""
        r1 = btable.rows[i].cells[0].paragraphs[0].add_run(label)
        r2 = btable.rows[i].cells[1].paragraphs[0].add_run(value)
        _set_run_font(r1, size=11, bold=(i >= 2))
        _set_run_font(r2, size=11, bold=(i >= 2))

    # Колонтитул
    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = fp.add_run("🐾  1")
    _set_run_font(fr, size=10, color=BLUE)

    if not output_path:
        safe = "".join(ch if ch.isalnum() else "_" for ch in (pet.get("name") or "pet"))
        output_path = os.path.join(EXPORTS_DIR, f"passport_{pet_id}_{safe}.docx")

    doc.save(output_path)
    return output_path
