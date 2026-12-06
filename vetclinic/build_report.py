# -*- coding: utf-8 -*-
"""Генерация отчёта УП.01 (вариант 21) в один .docx."""
from __future__ import annotations

import os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "Отчет_УП01_Вариант21_Учет_животных.docx")

FONT = "Times New Roman"


def set_run_font(run, size=14, bold=False, italic=False):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)


def set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=True,
                         space_before=0, space_after=0, line_spacing=1.5):
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line_spacing
    if first_line and align == WD_ALIGN_PARAGRAPH.JUSTIFY:
        pf.first_line_indent = Cm(1.25)
    else:
        pf.first_line_indent = Cm(0)


def add_text(doc, text, *, size=14, bold=False, italic=False,
             align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=True,
             space_before=0, space_after=0, line_spacing=1.5, style=None):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    set_paragraph_format(p, align=align, first_line=first_line,
                         space_before=space_before, space_after=space_after,
                         line_spacing=line_spacing)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic)
    return p


def add_heading1(doc, text):
    p = doc.add_paragraph(style="Heading 1")
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False,
                         space_before=12, space_after=12, line_spacing=1.5)
    # clear default runs
    if p.runs:
        p.runs[0].text = text
        set_run_font(p.runs[0], size=16, bold=True)
    else:
        run = p.add_run(text)
        set_run_font(run, size=16, bold=True)
    return p


def add_heading2(doc, text):
    p = doc.add_paragraph(style="Heading 2")
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, first_line=False,
                         space_before=10, space_after=8, line_spacing=1.5)
    if p.runs:
        p.runs[0].text = text
        set_run_font(p.runs[0], size=14, bold=True)
    else:
        run = p.add_run(text)
        set_run_font(run, size=14, bold=True)
    return p


def add_heading3(doc, text):
    p = doc.add_paragraph(style="Heading 3")
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, first_line=False,
                         space_before=8, space_after=6, line_spacing=1.5)
    if p.runs:
        p.runs[0].text = text
        set_run_font(p.runs[0], size=14, bold=True)
    else:
        run = p.add_run(text)
        set_run_font(run, size=14, bold=True)
    return p


def add_toc(doc):
    """Вставляет поле оглавления (обновить в Word: ПКМ → Обновить поле / F9)."""
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, first_line=False, line_spacing=1.5)
    run = p.add_run()
    set_run_font(run, size=14)

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")

    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-3" \\h \\z \\u '

    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")

    # placeholder text until updated
    text = OxmlElement("w:t")
    text.text = "Щёлкните правой кнопкой мыши по оглавлению и выберите «Обновить поле»."

    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    r = run._r
    r.append(fld_begin)
    r.append(instr)
    r.append(fld_sep)
    r.append(text)
    r.append(fld_end)


def shade_header_row(row):
    for cell in row.cells:
        tc = cell._tc
        tcPr = tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "D9E2F3")
        shd.set(qn("w:val"), "clear")
        tcPr.append(shd)


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, line_spacing=1.0)
        run = p.add_run(h)
        set_run_font(run, size=12, bold=True)
    shade_header_row(table.rows[0])
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = table.rows[r_i + 1].cells[c_i]
            cell.text = ""
            p = cell.paragraphs[0]
            set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, first_line=False, line_spacing=1.0)
            run = p.add_run(str(val))
            set_run_font(run, size=11)
    doc.add_paragraph()


def configure_styles(doc):
    styles = doc.styles

    normal = styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(14)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(1.25)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for name, size, center in [("Heading 1", 16, True), ("Heading 2", 14, False), ("Heading 3", 14, False)]:
        st = styles[name]
        st.font.name = FONT
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)
        st._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
        st.paragraph_format.space_before = Pt(12 if name == "Heading 1" else 8)
        st.paragraph_format.space_after = Pt(8)
        st.paragraph_format.line_spacing = 1.5
        st.paragraph_format.first_line_indent = Cm(0)


def build():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(1.5)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)

    configure_styles(doc)

    # ========== ТИТУЛЬНЫЙ ЛИСТ ==========
    add_text(doc, "Министерство образования Московской области",
             size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, line_spacing=1.0)
    add_text(doc, "ГОУ ВО МО «Государственный гуманитарно-технологический университет» (ГГТУ)",
             size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, line_spacing=1.0)
    add_text(doc, "Ликино-Дулевский политехнический колледж – филиал ГГТУ",
             size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, line_spacing=1.0, space_after=24)

    for _ in range(2):
        doc.add_paragraph()

    add_text(doc, "О Т Ч Ё Т", size=20, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
             first_line=False, line_spacing=1.0, space_after=6)
    add_text(doc, "ПО УЧЕБНОЙ ПРАКТИКЕ", size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
             first_line=False, line_spacing=1.0, space_after=12)
    add_text(doc, "ПМ.01 Разработка модулей программного обеспечения для компьютерных систем",
             size=14, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, line_spacing=1.0)
    add_text(doc, "(код и наименование ПМ)", size=12, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER,
             first_line=False, line_spacing=1.0, space_after=18)
    add_text(doc, "Тема индивидуального задания: «Учёт животных в ветеринарной клинике» (вариант 21)",
             size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, line_spacing=1.5, space_after=18)

    add_text(doc, "Обучающегося _______________________________________________",
             size=14, align=WD_ALIGN_PARAGRAPH.LEFT, first_line=False, line_spacing=1.5)
    add_text(doc, "Ф.И.О.", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, line_spacing=1.0)
    add_text(doc, "Курс ________       группа ________________________________",
             size=14, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=False, line_spacing=1.5)
    add_text(doc, "Специальность 09.02.07 Информационные системы и программирование",
             size=14, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=False, line_spacing=1.5)
    add_text(doc, "Место практики Ликино-Дулевский политехнический колледж – филиал ГГТУ",
             size=14, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=False, line_spacing=1.5)
    add_text(doc,
             "Период практики 22.09.2025 г. – 28.09.2025 г., 20.10.2025 г. – 26.10.2025 г., "
             "02.02.2026 г. – 08.02.2026 г., 02.03.2026 г. – 08.03.2026 г.",
             size=14, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=False, line_spacing=1.5, space_after=12)
    add_text(doc, "Руководители практики от колледжа:",
             size=14, align=WD_ALIGN_PARAGRAPH.LEFT, first_line=False, line_spacing=1.5)
    add_text(doc, "_______________________________________________",
             size=14, align=WD_ALIGN_PARAGRAPH.LEFT, first_line=False, line_spacing=1.5)
    add_text(doc, "_______________________________________________",
             size=14, align=WD_ALIGN_PARAGRAPH.LEFT, first_line=False, line_spacing=1.5)
    add_text(doc, "_______________________________________________",
             size=14, align=WD_ALIGN_PARAGRAPH.LEFT, first_line=False, line_spacing=1.5)
    add_text(doc, "Ф.И.О.", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, line_spacing=1.0)

    for _ in range(4):
        doc.add_paragraph()
    add_text(doc, "г. Ликино-Дулево", size=14, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, line_spacing=1.0)
    add_text(doc, "2026 г.", size=14, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=False, line_spacing=1.0)

    doc.add_page_break()

    # ========== СОДЕРЖАНИЕ ==========
    add_text(doc, "СОДЕРЖАНИЕ", size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
             first_line=False, space_after=12, line_spacing=1.5)
    add_toc(doc)
    add_text(doc,
             "Примечание: после открытия файла в Microsoft Word нажмите Ctrl+A, затем F9 "
             "(или ПКМ по оглавлению → «Обновить поле» → «Обновить целиком»), чтобы "
             "автоматически сформировались номера страниц.",
             size=12, italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=False, space_before=12)

    doc.add_page_break()

    # ========== ВВЕДЕНИЕ ==========
    add_heading1(doc, "ВВЕДЕНИЕ")
    add_text(doc,
             "Учебная практика по профессиональному модулю ПМ.01 «Разработка модулей "
             "программного обеспечения для компьютерных систем» направлена на закрепление "
             "умений по проектированию, разработке, тестированию и документированию "
             "программных модулей для компьютерных систем.")
    add_text(doc,
             "Индивидуальное задание (вариант 21) — разработка клиент-серверного приложения "
             "«Учёт животных в ветеринарной клинике». Предметная область включает регистрацию "
             "владельцев и питомцев, запись на приём к врачу, ведение истории прививок, "
             "автоматический расчёт стоимости услуг, формирование печатных форм и импорт "
             "данных из файла.")
    add_text(doc,
             "Цель практики: разработать программный комплекс, состоящий из серверной части "
             "с REST API (FastAPI + uvicorn), настольного клиента (tkinter) и веб-интерфейса, "
             "работающих с базой данных PostgreSQL 18.")
    add_text(doc, "Задачи практики:")
    for item in [
        "разработать техническое задание на приложение;",
        "спроектировать интерфейс настольного и веб-клиента;",
        "спроектировать и создать базу данных PostgreSQL, реализовать модуль классов;",
        "реализовать API-функции GET, POST, PUT, DELETE и клиентские приложения;",
        "реализовать вывод отчётов в форматах .docx, .xlsx, .pdf и импорт владельцев из CSV;",
        "провести модульное тестирование (pytest) и отладку;",
        "описать мобильную версию интерфейса и техническую документацию.",
    ]:
        add_text(doc, "– " + item, first_line=False)

    # ========== 1 ТЗ ==========
    add_heading1(doc, "1. РАЗРАБОТКА ТЕХНИЧЕСКОГО ЗАДАНИЯ")
    add_text(doc,
             "Наименование программного продукта: информационно-программный комплекс "
             "«Учёт животных в ветеринарной клинике».")
    add_text(doc,
             "Назначение: автоматизация учёта владельцев, питомцев, приёмов и прививок "
             "в ветеринарной клинике, расчёт стоимости приёма и вакцинации, формирование "
             "паспорта питомца и сопутствующих отчётов.")
    add_heading2(doc, "1.1. Функциональные требования")
    add_text(doc, "Система должна обеспечивать:")
    for item in [
        "регистрацию, просмотр, изменение и удаление владельцев и питомцев;",
        "запись на приём к врачу с автоподстановкой стоимости из тарифа врача;",
        "ведение истории прививок с авторасчётом даты ревакцинации и цены вакцины;",
        "поиск и фильтрацию записей;",
        "расчёт сумм по питомцу (приёмы, вакцинации, итого, к оплате);",
        "печать паспорта питомца (.docx), графика прививок (.xlsx), направления на анализ (.pdf);",
        "импорт базы владельцев из файла .csv;",
        "работу через настольное приложение и веб-сайт.",
    ]:
        add_text(doc, "– " + item, first_line=False)

    add_heading2(doc, "1.2. Требования к составу технических средств")
    add_text(doc,
             "Минимальные требования: персональный компьютер под управлением ОС Windows 10/11, "
             "процессор x64, ОЗУ не менее 4 ГБ, свободное место на диске не менее 1 ГБ, "
             "установленные PostgreSQL 18 и Python 3.12.")

    add_heading2(doc, "1.3. Требования к информационно-программной совместимости")
    add_text(doc,
             "Серверная часть: Python 3.12, FastAPI, uvicorn, psycopg2, Jinja2. "
             "Клиентская часть: tkinter (настольное приложение), HTML/CSS веб-интерфейс. "
             "СУБД: PostgreSQL 18. Формирование отчётов: python-docx, openpyxl, reportlab.")

    add_heading2(doc, "1.4. Требования к надёжности")
    add_text(doc,
             "Целостность данных обеспечивается первичными и внешними ключами, ограничениями "
             "CHECK и UNIQUE, а также триггерами PostgreSQL (авторасчёт цены приёма и "
             "вакцинации, контроль остатка вакцин на складе). Ошибки пользовательского ввода "
             "обрабатываются на стороне клиента и сервера.")

    # ========== 2 ИНТЕРФЕЙС ==========
    add_heading1(doc, "2. ПРОЕКТИРОВАНИЕ ИНТЕРФЕЙСА ПРИЛОЖЕНИЯ")
    add_text(doc,
             "Интерфейс спроектирован в двух вариантах: настольное приложение на tkinter и "
             "веб-интерфейс на шаблонах Jinja2. Структура окон/страниц соответствует типовым "
             "формам: список записей, карточка/форма добавления и редактирования, раздел отчётов.")

    add_heading2(doc, "2.1. Главное окно настольного приложения")
    add_text(doc,
             "Главное окно содержит вкладки: «Владельцы», «Питомцы», «Приёмы», «Прививки», "
             "«Расчёты», «Отчёты». На каждой вкладке списка предусмотрены поиск, добавление, "
             "изменение и удаление записей.")

    add_heading2(doc, "2.2. Формы списка и карточки записи")
    add_text(doc,
             "Форма списка отображает таблицу записей (Treeview). Карточка добавления/"
             "редактирования реализована модальным диалогом с полями ввода, выпадающими "
             "списками (владелец, врач, вакцина, статус) и проверкой обязательных полей.")

    add_heading2(doc, "2.3. Веб-интерфейс")
    add_text(doc,
             "Веб-сайт доступен по адресу http://127.0.0.1:8000. Навигация: главная, владельцы, "
             "питомцы, приёмы, прививки, отчёты, документация API (/docs). Для каждой сущности "
             "реализованы просмотр списка, добавление, изменение и удаление. На главной "
             "странице выводится сводка расчётов по питомцам.")

    add_heading2(doc, "2.4. Формы формирования отчётов")
    add_text(doc,
             "В настольном и веб-клиенте предусмотрены действия: выгрузка паспорта питомца "
             "(.docx) по шаблону международного ветеринарного паспорта; график прививок "
             "(.xlsx); направление на анализ (.pdf).")

    # ========== 3 БД ==========
    add_heading1(doc, "3. ПРОЕКТИРОВАНИЕ И СОЗДАНИЕ БАЗЫ ДАННЫХ")
    add_heading2(doc, "3.1. Разработка структуры БД")
    add_text(doc,
             "База данных uchet создана в СУБД PostgreSQL 18. Основные сущности: Владелец "
             "(owners), Питомец (pets), Врач (doctors), Приём (appointments), Вакцина "
             "(vaccines), Прививка (vaccinations), График врача (doctor_schedules). "
             "Для расчётов добавлены поля visit_price, price, paid и представление "
             "v_pet_billing.")

    add_text(doc, "Словарь данных основных таблиц:")
    add_table(
        doc,
        ["Ключ", "Атрибут", "Тип", "Обяз.", "Примечание"],
        [
            ["ПК", "owners.owner_id", "SERIAL", "Да", "Идентификатор владельца"],
            ["", "owners.full_name", "VARCHAR(150)", "Да", "ФИО владельца"],
            ["УК", "owners.phone", "VARCHAR(20)", "Да", "Телефон (уникальный)"],
            ["", "owners.address", "VARCHAR(255)", "Нет", "Адрес"],
            ["ПК", "pets.pet_id", "SERIAL", "Да", "Идентификатор питомца"],
            ["ВК", "pets.owner_id", "INTEGER", "Да", "Ссылка на владельца"],
            ["", "pets.name", "VARCHAR(50)", "Да", "Кличка"],
            ["", "pets.species", "VARCHAR(50)", "Да", "Вид животного"],
            ["", "pets.gender", "VARCHAR(10)", "Да", "Пол"],
            ["", "pets.color", "VARCHAR(100)", "Нет", "Окрас шерсти"],
            ["", "pets.coat_marks", "VARCHAR(255)", "Нет", "Отметины / особые приметы"],
            ["", "pets.stamp", "VARCHAR(50)", "Нет", "Клеймо"],
            ["ПК", "appointments.appointment_id", "SERIAL", "Да", "Идентификатор приёма"],
            ["", "appointments.price", "NUMERIC(10,2)", "Да", "Стоимость приёма"],
            ["ПК", "vaccinations.vaccination_id", "SERIAL", "Да", "Идентификатор прививки"],
            ["", "vaccinations.price", "NUMERIC(10,2)", "Да", "Стоимость вакцинации"],
            ["", "vaccines.price", "NUMERIC(10,2)", "Да", "Прайс вакцины"],
            ["", "doctors.visit_price", "NUMERIC(10,2)", "Да", "Тариф приёма врача"],
        ],
    )

    add_heading2(doc, "3.2. Создание модели базы данных")
    add_text(doc,
             "Логическая модель: один владелец имеет много питомцев; питомец связан с "
             "множеством приёмов и прививок; приём связан с врачом; прививка связана с "
             "вакциной и опционально с приёмом. Физическая модель реализована SQL-скриптами "
             "schema_tables.sql и seed.sql, инициализация выполняется модулем db/init_db.py.")
    add_text(doc,
             "Триггеры: fn_set_appointment_price — подставляет цену приёма из doctors.visit_price; "
             "fn_process_vaccination — считает next_due_date, подставляет цену вакцины и "
             "списывает дозу со склада.")

    add_heading2(doc, "3.3. Модуль классов")
    add_text(doc,
             "В каталоге models/entities.py реализованы классы сущностей Owner, Pet, "
             "Appointment, Vaccination (dataclass) с методом to_dict(). Класс доступа к "
             "данным Repository (data/repository.py) инкапсулирует CRUD, поиск, импорт CSV "
             "и расчёты. Классы формирования отчётов расположены в reports/: passport.py, "
             "vaccinations_xlsx.py, referral_pdf.py. Подключение к БД — db/connection.py.")

    # ========== 4 МОДУЛИ ==========
    add_heading1(doc, "4. РАЗРАБОТКА ПРОГРАММНЫХ МОДУЛЕЙ")
    add_heading2(doc, "4.1. Создание сервера")
    add_text(doc,
             "Серверная часть реализована на FastAPI и запускается через uvicorn "
             "(web/main.py). Модуль подключения к БД использует psycopg2 и параметры "
             "из config.py (host, port, dbname=uchet, user, password).")

    add_heading3(doc, "Модуль функций доступа к данным API")
    add_text(doc, "Реализованы REST-эндпоинты:")
    add_table(
        doc,
        ["Метод", "Путь", "Назначение"],
        [
            ["GET", "/api/owners, /api/pets, ...", "Список / поиск записей"],
            ["POST", "/api/owners, /api/pets, ...", "Добавление записи"],
            ["PUT", "/api/owners/{id}, /api/pets/{id}, ...", "Изменение записи"],
            ["DELETE", "/api/.../{id}", "Удаление записи"],
            ["GET", "/reports/passport/{pet_id}", "Паспорт .docx"],
            ["GET", "/reports/xlsx", "График прививок .xlsx"],
            ["GET", "/reports/pdf/{pet_id}", "Направление .pdf"],
        ],
    )
    add_text(doc,
             "Документация OpenAPI доступна по адресу /docs. HTML-страницы используют те же "
             "операции через формы (POST) для удобства пользователя.")

    add_heading2(doc, "4.2. Создание клиента")
    add_text(doc,
             "Настольный клиент desktop/app.py — приложение tkinter с вкладками сущностей, "
             "диалогами добавления/редактирования, импортом CSV и выгрузкой отчётов. "
             "Веб-клиент — набор шаблонов Jinja2 со списками, формами и кнопками изменения/"
             "удаления. Оба клиента работают с одной БД PostgreSQL.")

    add_heading2(doc, "4.3. Реализация модулей вывода на печать")
    add_heading3(doc, "Вывод в шаблон .docx")
    add_text(doc,
             "Модуль reports/passport.py формирует международный ветеринарный паспорт: "
             "разделы «Владелец» (ФИО, адрес, телефон) и «Описание» (кличка, дата рождения, "
             "вид, пол, порода, окрас, отметины, клеймо), а также страницу истории прививок "
             "и расчёта стоимости услуг.")
    add_heading3(doc, "Создание документа .xlsx")
    add_text(doc,
             "Модуль reports/vaccinations_xlsx.py формирует график прививок и лист «Расчёт» "
             "со сводными суммами по питомцам (библиотека openpyxl).")
    add_heading3(doc, "Создание документа .pdf")
    add_text(doc,
             "Модуль reports/referral_pdf.py формирует направление на анализ (библиотека "
             "reportlab) с данными владельца и питомца.")

    add_heading2(doc, "4.4. Реализация импорта данных из файла в базу данных")
    add_text(doc,
             "Импорт владельцев выполняется из CSV (колонки full_name, phone, email, address). "
             "Метод Repository.import_owners_csv поддерживает также русские заголовки. "
             "Импорт доступен в настольном приложении (диалог выбора файла) и на веб-странице "
             "«Владельцы» (загрузка файла). Пример файла: samples/owners.csv.")

    add_heading2(doc, "4.5. Загрузка приложения в репозиторий GitHub")
    add_text(doc,
             "Исходный код проекта размещается в каталоге vetclinic и подлежит загрузке в "
             "репозиторий GitHub согласно требованиям учебной практики. В репозиторий "
             "включаются исходные модули, SQL-скрипты, requirements.txt и README с "
             "инструкцией по запуску. Учётные данные БД в публичный репозиторий не "
             "публикуются.")

    # ========== 5 ТЕСТИРОВАНИЕ ==========
    add_heading1(doc, "5. ТЕСТИРОВАНИЕ И ОТЛАДКА")
    add_heading2(doc, "5.1. Проведение модульного тестирования")
    add_text(doc,
             "Модульное тестирование выполнено с использованием фреймворка pytest. "
             "Подготовлены три отдельных модуля тестов:")
    add_table(
        doc,
        ["Файл", "Тест", "Проверяемое поведение"],
        [
            ["tests/test_owner_entity.py", "test_owner_to_dict", "Сериализация сущности Owner"],
            ["tests/test_pet_entity.py", "test_pet_to_dict_serializes_birth_date", "Дата рождения питомца в ISO-строку"],
            ["tests/test_repository_update.py", "test_update_owner_changes_data", "Изменение данных владельца в БД"],
        ],
    )
    add_text(doc,
             "Команда запуска: python -m pytest tests -v. Результат выполнения: 3 passed.")

    add_heading2(doc, "5.2. Отладка программы")
    add_text(doc,
             "В ходе отладки устранены: несовместимость TemplateResponse FastAPI/Starlette "
             "(новый порядок аргументов request, name, context); проблемы установки "
             "PostgreSQL 18; проверка ограничений целостности при удалении связанных записей. "
             "Контрольный пример: питомец «Дина», владелец «Иванов И.И.», выгрузка паспорта "
             "и проверка авторасчёта стоимости приёма/вакцинации.")

    # ========== 6 МОБИЛЬНАЯ ВЕРСИЯ ==========
    add_heading1(doc, "6. РАЗРАБОТКА МОБИЛЬНОЙ ВЕРСИИ")
    add_text(doc,
             "Мобильная версия реализована как адаптивный веб-интерфейс (CSS media queries), "
             "доступный с мобильного браузера при запуске uvicorn. Основные экраны:")
    for item in [
        "экран списка записей (владельцы/питомцы/приёмы/прививки) — вертикальная таблица "
        "с кнопками действий;",
        "карточка записи — просмотр ключевых полей сущности;",
        "форма добавления/изменения записи — компактные поля ввода и кнопки сохранения.",
    ]:
        add_text(doc, "– " + item, first_line=False)
    add_text(doc,
             "Адаптация обеспечивает корректное отображение на ширине экрана смартфона: "
             "одноколоночная раскладка, крупные элементы управления, упрощённая навигация.")

    # ========== 7 ДОКУМЕНТАЦИЯ ==========
    add_heading1(doc, "7. РАЗРАБОТКА ТЕХНИЧЕСКОЙ ДОКУМЕНТАЦИИ")
    add_heading2(doc, "7.1. Руководство пользователя")
    add_text(doc,
             "Для запуска настольного приложения выполнить: python desktop/app.py "
             "(предварительно инициализировать БД: python db/init_db.py). "
             "Для запуска веб-сайта: uvicorn web.main:app --host 127.0.0.1 --port 8000. "
             "Далее пользователь выбирает нужный раздел, добавляет или изменяет записи, "
             "формирует отчёты на вкладке/странице «Отчёты».")

    add_heading2(doc, "7.2. Руководство программиста")
    add_text(doc,
             "Структура проекта: config.py — настройки БД; db/ — схема и подключение; "
             "models/ — сущности; data/repository.py — доступ к данным; reports/ — отчёты; "
             "desktop/ — tkinter-клиент; web/ — FastAPI и шаблоны; tests/ — модульные тесты. "
             "При расширении предметной области рекомендуется добавлять поля в SQL-схему, "
             "методы Repository и соответствующие формы клиентов.")

    add_heading2(doc, "7.3. Руководство системного программиста")
    add_text(doc,
             "Установка: PostgreSQL 18; Python 3.12; pip install -r requirements.txt; "
             "настройка пароля в config.py; python db/init_db.py. "
             "Служба postgresql-x64-18 должна быть запущена. Порт веб-сервера по умолчанию — 8000.")

    add_heading2(doc, "7.4. Методика тестирования и испытания программы")
    add_text(doc, "Методика испытания включает:")
    for item in [
        "модульные тесты pytest (автоматический прогон);",
        "проверку CRUD-операций через настольный и веб-клиент;",
        "проверку авторасчёта цены приёма и вакцинации;",
        "контрольную выгрузку паспорта .docx, графика .xlsx и направления .pdf;",
        "импорт owners.csv и контроль появления новых записей.",
    ]:
        add_text(doc, "– " + item, first_line=False)
    add_text(doc,
             "Критерий успешности: отсутствие критических ошибок, корректность данных в БД "
             "и соответствие печатных форм шаблону паспорта.")

    # ========== ЗАКЛЮЧЕНИЕ ==========
    add_heading1(doc, "ЗАКЛЮЧЕНИЕ")
    add_text(doc,
             "Учебную практику по ПМ.01 «Разработка модулей программного обеспечения для "
             "компьютерных систем» проходил в учебном учреждении Ликино-Дулевский "
             "политехнический колледж – филиал ГГТУ.")
    add_text(doc, "Во время учебной практики выполнялись следующие виды работ:")
    for item in [
        "анализ и проектирование программных решений;",
        "разработка программных модулей для информационной системы учёта животных;",
        "проведение тестирования, отладки и оптимизации программных модулей;",
        "проектирование мобильной (адаптивной) версии интерфейса;",
        "оформление технической документации.",
    ]:
        add_text(doc, "– " + item, first_line=False)

    add_text(doc,
             "В соответствии с постановкой задачи (вариант 21) разработан программный модуль "
             "со следующей структурой данных: владелец (ФИО, телефон, email, адрес); питомец "
             "(кличка, вид, порода, пол, дата рождения, окрас, отметины, клеймо, чип); "
             "приём (дата, причина, диагноз, статус, цена, оплата); прививка (дата, серия, "
             "дата ревакцинации, цена); врач и вакцина с тарифами для расчёта стоимости.")
    add_text(doc,
             "Разработано приложение с функциональными возможностями: добавление, удаление "
             "и редактирование владельцев, питомцев, приёмов и прививок; поиск и фильтрация; "
             "автоматический расчёт стоимости приёма и вакцинации; формирование паспорта "
             "питомца (.docx), графика прививок (.xlsx), направления на анализ (.pdf); "
             "импорт владельцев из CSV.")
    add_text(doc,
             "Хранение данных организовано в СУБД PostgreSQL 18. Для разработки использовались "
             "Python 3.12, FastAPI, uvicorn, tkinter, python-docx, openpyxl, reportlab, pytest.")
    add_text(doc,
             "В техническом задании отражены требования к составу технических средств, "
             "информационно-программной совместимости и надёжности. Произведены отладка и "
             "модульное тестирование. На основании созданного программного модуля разработана "
             "техническая документация.")

    # ========== ЛИТЕРАТУРА ==========
    add_heading1(doc, "СПИСОК ЛИТЕРАТУРЫ")
    refs = [
        "1. Федоров, Д. Ю. Программирование на языке высокого уровня Python : учебное пособие "
        "для среднего профессионального образования / Д. Ю. Федоров. — 4-е изд., перераб. и доп. — "
        "Москва : Издательство Юрайт, 2023. — 214 с.",
        "2. Подбельский, В. В. Программирование. Базовый курс : учебник для среднего "
        "профессионального образования. — Москва : Издательство Юрайт, 2023.",
        "3. Документация PostgreSQL 18. — URL: https://www.postgresql.org/docs/18/",
        "4. Документация FastAPI. — URL: https://fastapi.tiangolo.com/",
        "5. Документация библиотеки python-docx. — URL: https://python-docx.readthedocs.io/",
        "6. Документация pytest. — URL: https://docs.pytest.org/",
        "7. ГОСТ 19.201-78. ЕСПД. Техническое задание. Требования к содержанию и оформлению.",
        "8. ГОСТ 19.503-79. ЕСПД. Руководство системного программиста. Требования к содержанию "
        "и оформлению.",
        "9. ГОСТ 19.504-79. ЕСПД. Руководство программиста. Требования к содержанию и оформлению.",
        "10. ГОСТ 19.505-79. ЕСПД. Руководство оператора. Требования к содержанию и оформлению.",
    ]
    for ref in refs:
        add_text(doc, ref, first_line=False, space_after=6)

    # update fields on open (Word)
    settings = doc.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)

    doc.save(OUT_PATH)
    print("Saved:", OUT_PATH)


if __name__ == "__main__":
    build()
