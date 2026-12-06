"""Настольное приложение «Учёт животных в ветеринарной клинике»."""
from __future__ import annotations

import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from data.repository import repo
from reports.passport import generate_pet_passport
from reports.vaccinations_xlsx import generate_vaccination_schedule
from reports.referral_pdf import generate_analysis_referral


class VetApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Учёт животных в ветеринарной клинике — вариант 21")
        self.geometry("1100x650")
        self.minsize(900, 550)

        style = ttk.Style(self)
        if "vista" in style.theme_names():
            style.theme_use("vista")

        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.owners_tab = OwnersTab(notebook)
        self.pets_tab = PetsTab(notebook)
        self.appointments_tab = AppointmentsTab(notebook)
        self.vaccinations_tab = VaccinationsTab(notebook)
        self.billing_tab = BillingTab(notebook)
        self.reports_tab = ReportsTab(notebook)

        notebook.add(self.owners_tab, text="Владельцы")
        notebook.add(self.pets_tab, text="Питомцы")
        notebook.add(self.appointments_tab, text="Приёмы")
        notebook.add(self.vaccinations_tab, text="Прививки")
        notebook.add(self.billing_tab, text="Расчёты")
        notebook.add(self.reports_tab, text="Отчёты")


class SearchBar(ttk.Frame):
    def __init__(self, master, on_search, on_add=None, on_edit=None, on_delete=None, extra=None):
        super().__init__(master)
        self.var = tk.StringVar()
        ttk.Label(self, text="Поиск:").pack(side=tk.LEFT)
        entry = ttk.Entry(self, textvariable=self.var, width=40)
        entry.pack(side=tk.LEFT, padx=6)
        entry.bind("<Return>", lambda e: on_search(self.var.get()))
        ttk.Button(self, text="Найти", command=lambda: on_search(self.var.get())).pack(side=tk.LEFT, padx=2)
        ttk.Button(self, text="Сброс", command=lambda: (self.var.set(""), on_search(""))).pack(side=tk.LEFT, padx=2)
        if on_add:
            ttk.Button(self, text="Добавить", command=on_add).pack(side=tk.LEFT, padx=6)
        if on_edit:
            ttk.Button(self, text="Изменить", command=on_edit).pack(side=tk.LEFT, padx=2)
        if on_delete:
            ttk.Button(self, text="Удалить", command=on_delete).pack(side=tk.LEFT, padx=2)
        if extra:
            for text, cmd in extra:
                ttk.Button(self, text=text, command=cmd).pack(side=tk.LEFT, padx=2)


class OwnersTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        bar = SearchBar(
            self,
            on_search=self.reload,
            on_add=self.add,
            on_edit=self.edit,
            on_delete=self.delete,
            extra=[("Импорт CSV", self.import_csv)],
        )
        bar.pack(fill=tk.X, pady=6)
        cols = ("owner_id", "full_name", "phone", "email", "address")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        headings = {
            "owner_id": "ID",
            "full_name": "ФИО",
            "phone": "Телефон",
            "email": "Email",
            "address": "Адрес",
        }
        for c in cols:
            self.tree.heading(c, text=headings[c])
            self.tree.column(c, width=140 if c != "address" else 260)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.reload("")

    def selected_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return int(self.tree.item(sel[0], "values")[0])

    def reload(self, search=""):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for row in repo.list_owners(search):
            self.tree.insert(
                "",
                tk.END,
                values=(row["owner_id"], row["full_name"], row["phone"], row.get("email") or "", row.get("address") or ""),
            )

    def add(self):
        data = OwnerDialog(self).show()
        if data:
            repo.add_owner(data)
            self.reload()

    def edit(self):
        oid = self.selected_id()
        if not oid:
            messagebox.showinfo("Внимание", "Выберите владельца")
            return
        current = repo.get_owner(oid)
        data = OwnerDialog(self, current).show()
        if data:
            repo.update_owner(oid, data)
            self.reload()

    def delete(self):
        oid = self.selected_id()
        if not oid:
            return
        if messagebox.askyesno("Удаление", "Удалить владельца и связанных питомцев?"):
            repo.delete_owner(oid)
            self.reload()

    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            n = repo.import_owners_csv(path)
            messagebox.showinfo("Импорт", f"Импортировано владельцев: {n}")
            self.reload()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))


class OwnerDialog(tk.Toplevel):
    def __init__(self, master, data=None):
        super().__init__(master)
        self.title("Владелец")
        self.resizable(False, False)
        self.result = None
        data = data or {}
        self.vars = {
            "full_name": tk.StringVar(value=data.get("full_name") or ""),
            "phone": tk.StringVar(value=data.get("phone") or ""),
            "email": tk.StringVar(value=data.get("email") or ""),
            "address": tk.StringVar(value=data.get("address") or ""),
        }
        labels = [("ФИО", "full_name"), ("Телефон", "phone"), ("Email", "email"), ("Адрес", "address")]
        for i, (label, key) in enumerate(labels):
            ttk.Label(self, text=label).grid(row=i, column=0, sticky="w", padx=8, pady=4)
            ttk.Entry(self, textvariable=self.vars[key], width=40).grid(row=i, column=1, padx=8, pady=4)
        btns = ttk.Frame(self)
        btns.grid(row=len(labels), column=0, columnspan=2, pady=8)
        ttk.Button(btns, text="Сохранить", command=self._ok).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=4)
        self.transient(master)
        self.grab_set()

    def _ok(self):
        if not self.vars["full_name"].get().strip() or not self.vars["phone"].get().strip():
            messagebox.showwarning("Проверка", "ФИО и телефон обязательны")
            return
        self.result = {k: v.get().strip() or None for k, v in self.vars.items()}
        self.result["full_name"] = self.vars["full_name"].get().strip()
        self.result["phone"] = self.vars["phone"].get().strip()
        self.destroy()

    def show(self):
        self.wait_window()
        return self.result


class PetsTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        bar = SearchBar(self, on_search=self.reload, on_add=self.add, on_edit=self.edit, on_delete=self.delete)
        bar.pack(fill=tk.X, pady=6)
        cols = ("pet_id", "name", "species", "breed", "gender", "owner_name", "color")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        titles = {
            "pet_id": "ID",
            "name": "Кличка",
            "species": "Вид",
            "breed": "Порода",
            "gender": "Пол",
            "owner_name": "Владелец",
            "color": "Окрас",
        }
        for c in cols:
            self.tree.heading(c, text=titles[c])
            self.tree.column(c, width=120)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.reload("")

    def selected_id(self):
        sel = self.tree.selection()
        return int(self.tree.item(sel[0], "values")[0]) if sel else None

    def reload(self, search=""):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for row in repo.list_pets(search):
            self.tree.insert(
                "",
                tk.END,
                values=(
                    row["pet_id"],
                    row["name"],
                    row["species"],
                    row.get("breed") or "",
                    row["gender"],
                    row.get("owner_name") or "",
                    row.get("color") or "",
                ),
            )

    def add(self):
        data = PetDialog(self).show()
        if data:
            repo.add_pet(data)
            self.reload()

    def edit(self):
        pid = self.selected_id()
        if not pid:
            messagebox.showinfo("Внимание", "Выберите питомца")
            return
        data = PetDialog(self, repo.get_pet(pid)).show()
        if data:
            repo.update_pet(pid, data)
            self.reload()

    def delete(self):
        pid = self.selected_id()
        if pid and messagebox.askyesno("Удаление", "Удалить питомца?"):
            try:
                repo.delete_pet(pid)
                self.reload()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))


class PetDialog(tk.Toplevel):
    def __init__(self, master, data=None):
        super().__init__(master)
        self.title("Питомец")
        self.result = None
        data = data or {}
        owners = repo.list_owners()
        self.owner_map = {f"{o['owner_id']}: {o['full_name']}": o["owner_id"] for o in owners}
        owner_values = list(self.owner_map.keys())
        current_owner = None
        if data.get("owner_id"):
            for k, v in self.owner_map.items():
                if v == data["owner_id"]:
                    current_owner = k
                    break

        fields = [
            ("Владелец", "owner"),
            ("Кличка", "name"),
            ("Вид", "species"),
            ("Порода", "breed"),
            ("Пол", "gender"),
            ("Дата рождения (ГГГГ-ММ-ДД)", "birth_date"),
            ("Окрас", "color"),
            ("Отметины", "coat_marks"),
            ("Клеймо", "stamp"),
            ("Чип", "chip_number"),
        ]
        self.vars = {}
        for i, (label, key) in enumerate(fields):
            ttk.Label(self, text=label).grid(row=i, column=0, sticky="w", padx=8, pady=3)
            if key == "owner":
                self.owner_cb = ttk.Combobox(self, values=owner_values, width=37, state="readonly")
                if current_owner:
                    self.owner_cb.set(current_owner)
                elif owner_values:
                    self.owner_cb.set(owner_values[0])
                self.owner_cb.grid(row=i, column=1, padx=8, pady=3)
            elif key == "gender":
                var = tk.StringVar(value=data.get("gender") or "Самка")
                self.vars[key] = var
                ttk.Combobox(self, textvariable=var, values=["Самка", "Самец"], width=37, state="readonly").grid(
                    row=i, column=1, padx=8, pady=3
                )
            else:
                var = tk.StringVar(value=str(data.get(key) or ""))
                self.vars[key] = var
                ttk.Entry(self, textvariable=var, width=40).grid(row=i, column=1, padx=8, pady=3)

        btns = ttk.Frame(self)
        btns.grid(row=len(fields), column=0, columnspan=2, pady=8)
        ttk.Button(btns, text="Сохранить", command=self._ok).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=4)
        self.transient(master)
        self.grab_set()

    def _ok(self):
        owner_key = self.owner_cb.get()
        if not owner_key or not self.vars["name"].get().strip():
            messagebox.showwarning("Проверка", "Заполните владельца и кличку")
            return
        self.result = {
            "owner_id": self.owner_map[owner_key],
            "name": self.vars["name"].get().strip(),
            "species": self.vars["species"].get().strip() or "собака",
            "breed": self.vars["breed"].get().strip() or None,
            "gender": self.vars["gender"].get(),
            "birth_date": self.vars["birth_date"].get().strip() or None,
            "color": self.vars["color"].get().strip() or None,
            "coat_marks": self.vars["coat_marks"].get().strip() or None,
            "stamp": self.vars["stamp"].get().strip() or None,
            "chip_number": self.vars["chip_number"].get().strip() or None,
        }
        self.destroy()

    def show(self):
        self.wait_window()
        return self.result


class AppointmentsTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        bar = SearchBar(self, on_search=self.reload, on_add=self.add, on_edit=self.edit, on_delete=self.delete)
        bar.pack(fill=tk.X, pady=6)
        cols = ("appointment_id", "appointment_date", "pet_name", "doctor_name", "reason", "status", "price", "paid")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        titles = {
            "appointment_id": "ID",
            "appointment_date": "Дата",
            "pet_name": "Питомец",
            "doctor_name": "Врач",
            "reason": "Причина",
            "status": "Статус",
            "price": "Цена",
            "paid": "Оплачен",
        }
        for c in cols:
            self.tree.heading(c, text=titles[c])
            self.tree.column(c, width=110)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.reload("")

    def selected_id(self):
        sel = self.tree.selection()
        return int(self.tree.item(sel[0], "values")[0]) if sel else None

    def reload(self, search=""):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for row in repo.list_appointments(search):
            self.tree.insert(
                "",
                tk.END,
                values=(
                    row["appointment_id"],
                    row["appointment_date"],
                    row.get("pet_name"),
                    row.get("doctor_name"),
                    row.get("reason"),
                    row.get("status"),
                    f"{float(row.get('price') or 0):.2f}",
                    "Да" if row.get("paid") else "Нет",
                ),
            )

    def add(self):
        data = AppointmentDialog(self).show()
        if data:
            try:
                repo.add_appointment(data)
                self.reload()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def edit(self):
        aid = self.selected_id()
        if not aid:
            messagebox.showinfo("Внимание", "Выберите приём")
            return
        current = repo.get_appointment(aid)
        data = AppointmentDialog(self, current).show()
        if data:
            try:
                repo.update_appointment(aid, data)
                self.reload()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def delete(self):
        aid = self.selected_id()
        if aid and messagebox.askyesno("Удаление", "Удалить приём?"):
            repo.delete_appointment(aid)
            self.reload()


class AppointmentDialog(tk.Toplevel):
    def __init__(self, master, data=None):
        super().__init__(master)
        self.title("Запись на приём")
        self.result = None
        data = data or {}
        pets = repo.list_pets()
        doctors = repo.list_doctors()
        self.pet_map = {f"{p['pet_id']}: {p['name']}": p["pet_id"] for p in pets}
        self.doc_map = {f"{d['doctor_id']}: {d['full_name']} ({d['visit_price']} ₽)": d["doctor_id"] for d in doctors}

        self.pet_cb = ttk.Combobox(self, values=list(self.pet_map), width=40, state="readonly")
        self.doc_cb = ttk.Combobox(self, values=list(self.doc_map), width=40, state="readonly")
        self.date_var = tk.StringVar(value=str(data.get("appointment_date") or datetime.now().strftime("%Y-%m-%d %H:%M")))
        self.reason_var = tk.StringVar(value=data.get("reason") or "")
        self.status_var = tk.StringVar(value=data.get("status") or "Запланирован")
        self.price_var = tk.StringVar(value=str(data.get("price") or 0))
        self.paid_var = tk.BooleanVar(value=bool(data.get("paid")))
        self.diagnosis_var = tk.StringVar(value=data.get("diagnosis") or "")

        current_pet = next((k for k, v in self.pet_map.items() if v == data.get("pet_id")), None)
        current_doc = next((k for k, v in self.doc_map.items() if v == data.get("doctor_id")), None)
        if current_pet:
            self.pet_cb.set(current_pet)
        elif self.pet_map:
            self.pet_cb.set(list(self.pet_map)[0])
        if current_doc:
            self.doc_cb.set(current_doc)
        elif self.doc_map:
            self.doc_cb.set(list(self.doc_map)[0])

        rows = [
            ("Питомец", self.pet_cb),
            ("Врач", self.doc_cb),
            ("Дата и время", ttk.Entry(self, textvariable=self.date_var, width=42)),
            ("Причина", ttk.Entry(self, textvariable=self.reason_var, width=42)),
            ("Диагноз", ttk.Entry(self, textvariable=self.diagnosis_var, width=42)),
            ("Статус", ttk.Combobox(self, textvariable=self.status_var, values=["Запланирован", "Завершён", "Отменён"], width=40, state="readonly")),
            ("Цена", ttk.Entry(self, textvariable=self.price_var, width=42)),
        ]
        for i, (label, widget) in enumerate(rows):
            ttk.Label(self, text=label).grid(row=i, column=0, sticky="w", padx=8, pady=4)
            widget.grid(row=i, column=1, padx=8, pady=4)
        ttk.Checkbutton(self, text="Оплачен", variable=self.paid_var).grid(row=len(rows), column=1, sticky="w", padx=8)
        btns = ttk.Frame(self)
        btns.grid(row=len(rows) + 1, column=0, columnspan=2, pady=8)
        ttk.Button(btns, text="Сохранить", command=self._ok).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=4)
        self.transient(master)
        self.grab_set()

    def _ok(self):
        if not self.pet_cb.get() or not self.doc_cb.get() or not self.reason_var.get().strip():
            messagebox.showwarning("Проверка", "Заполните обязательные поля")
            return
        try:
            price = float(self.price_var.get() or 0)
        except ValueError:
            price = 0
        self.result = {
            "pet_id": self.pet_map[self.pet_cb.get()],
            "doctor_id": self.doc_map[self.doc_cb.get()],
            "appointment_date": self.date_var.get().strip(),
            "reason": self.reason_var.get().strip(),
            "diagnosis": self.diagnosis_var.get().strip() or None,
            "status": self.status_var.get(),
            "price": price,
            "paid": self.paid_var.get(),
        }
        self.destroy()

    def show(self):
        self.wait_window()
        return self.result


class VaccinationsTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        bar = SearchBar(self, on_search=self.reload, on_add=self.add, on_edit=self.edit, on_delete=self.delete)
        bar.pack(fill=tk.X, pady=6)
        cols = ("vaccination_id", "pet_name", "vaccine_name", "vaccination_date", "next_due_date", "price", "paid")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        titles = {
            "vaccination_id": "ID",
            "pet_name": "Питомец",
            "vaccine_name": "Вакцина",
            "vaccination_date": "Дата",
            "next_due_date": "Ревакцинация",
            "price": "Цена",
            "paid": "Оплачено",
        }
        for c in cols:
            self.tree.heading(c, text=titles[c])
            self.tree.column(c, width=120)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.reload("")

    def selected_id(self):
        sel = self.tree.selection()
        return int(self.tree.item(sel[0], "values")[0]) if sel else None

    def reload(self, search=""):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for row in repo.list_vaccinations(search=search):
            self.tree.insert(
                "",
                tk.END,
                values=(
                    row["vaccination_id"],
                    row.get("pet_name"),
                    row.get("vaccine_name"),
                    row.get("vaccination_date"),
                    row.get("next_due_date"),
                    f"{float(row.get('price') or 0):.2f}",
                    "Да" if row.get("paid") else "Нет",
                ),
            )

    def add(self):
        data = VaccinationDialog(self).show()
        if data:
            try:
                repo.add_vaccination(data)
                self.reload()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def edit(self):
        vid = self.selected_id()
        if not vid:
            messagebox.showinfo("Внимание", "Выберите прививку")
            return
        current = repo.get_vaccination(vid)
        data = VaccinationDialog(self, current).show()
        if data:
            try:
                repo.update_vaccination(vid, data)
                self.reload()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def delete(self):
        vid = self.selected_id()
        if vid and messagebox.askyesno("Удаление", "Удалить запись о прививке?"):
            repo.delete_vaccination(vid)
            self.reload()


class VaccinationDialog(tk.Toplevel):
    def __init__(self, master, data=None):
        super().__init__(master)
        self.title("Прививка")
        self.result = None
        data = data or {}
        pets = repo.list_pets()
        vaccines = repo.list_vaccines()
        self.pet_map = {f"{p['pet_id']}: {p['name']}": p["pet_id"] for p in pets}
        self.vac_map = {f"{v['vaccine_id']}: {v['name']} ({v['price']} ₽)": v["vaccine_id"] for v in vaccines}
        self.pet_cb = ttk.Combobox(self, values=list(self.pet_map), width=40, state="readonly")
        self.vac_cb = ttk.Combobox(self, values=list(self.vac_map), width=40, state="readonly")
        self.date_var = tk.StringVar(value=str(data.get("vaccination_date") or datetime.now().strftime("%Y-%m-%d")))
        self.next_due_var = tk.StringVar(value=str(data.get("next_due_date") or ""))
        self.batch_var = tk.StringVar(value=data.get("batch_number") or "")
        self.price_var = tk.StringVar(value=str(data.get("price") or 0))
        self.paid_var = tk.BooleanVar(value=bool(data.get("paid")))

        current_pet = next((k for k, v in self.pet_map.items() if v == data.get("pet_id")), None)
        current_vac = next((k for k, v in self.vac_map.items() if v == data.get("vaccine_id")), None)
        if current_pet:
            self.pet_cb.set(current_pet)
        elif self.pet_map:
            self.pet_cb.set(list(self.pet_map)[0])
        if current_vac:
            self.vac_cb.set(current_vac)
        elif self.vac_map:
            self.vac_cb.set(list(self.vac_map)[0])

        rows = [
            ("Питомец", self.pet_cb),
            ("Вакцина", self.vac_cb),
            ("Дата", ttk.Entry(self, textvariable=self.date_var, width=42)),
            ("Ревакцинация", ttk.Entry(self, textvariable=self.next_due_var, width=42)),
            ("Серия", ttk.Entry(self, textvariable=self.batch_var, width=42)),
            ("Цена", ttk.Entry(self, textvariable=self.price_var, width=42)),
        ]
        for i, (label, widget) in enumerate(rows):
            ttk.Label(self, text=label).grid(row=i, column=0, sticky="w", padx=8, pady=4)
            widget.grid(row=i, column=1, padx=8, pady=4)
        ttk.Checkbutton(self, text="Оплачено", variable=self.paid_var).grid(row=len(rows), column=1, sticky="w", padx=8)
        btns = ttk.Frame(self)
        btns.grid(row=len(rows) + 1, column=0, columnspan=2, pady=8)
        ttk.Button(btns, text="Сохранить", command=self._ok).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Отмена", command=self.destroy).pack(side=tk.LEFT, padx=4)
        self.transient(master)
        self.grab_set()

    def _ok(self):
        if not self.pet_cb.get() or not self.vac_cb.get():
            messagebox.showwarning("Проверка", "Выберите питомца и вакцину")
            return
        try:
            price = float(self.price_var.get() or 0)
        except ValueError:
            price = 0
        self.result = {
            "pet_id": self.pet_map[self.pet_cb.get()],
            "vaccine_id": self.vac_map[self.vac_cb.get()],
            "vaccination_date": self.date_var.get().strip(),
            "next_due_date": self.next_due_var.get().strip() or None,
            "batch_number": self.batch_var.get().strip() or None,
            "price": price,
            "paid": self.paid_var.get(),
        }
        self.destroy()

    def show(self):
        self.wait_window()
        return self.result


class BillingTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        ttk.Button(self, text="Обновить расчёты", command=self.reload).pack(anchor="w", padx=6, pady=6)
        cols = (
            "pet_id",
            "pet_name",
            "owner_name",
            "appointments_total",
            "vaccinations_total",
            "grand_total",
            "unpaid_total",
        )
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        titles = {
            "pet_id": "ID",
            "pet_name": "Питомец",
            "owner_name": "Владелец",
            "appointments_total": "Приёмы",
            "vaccinations_total": "Вакцинации",
            "grand_total": "Итого",
            "unpaid_total": "К оплате",
        }
        for c in cols:
            self.tree.heading(c, text=titles[c])
            self.tree.column(c, width=120)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.reload()

    def reload(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for row in repo.get_pet_billing():
            self.tree.insert(
                "",
                tk.END,
                values=(
                    row["pet_id"],
                    row["pet_name"],
                    row["owner_name"],
                    f"{float(row['appointments_total']):.2f}",
                    f"{float(row['vaccinations_total']):.2f}",
                    f"{float(row['grand_total']):.2f}",
                    f"{float(row['unpaid_total']):.2f}",
                ),
            )


class ReportsTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        pets = repo.list_pets()
        self.pet_map = {f"{p['pet_id']}: {p['name']}": p["pet_id"] for p in pets}
        ttk.Label(self, text="Питомец для отчёта:").pack(anchor="w", padx=10, pady=(12, 4))
        self.pet_cb = ttk.Combobox(self, values=list(self.pet_map), width=40, state="readonly")
        if self.pet_map:
            self.pet_cb.set(list(self.pet_map)[0])
        self.pet_cb.pack(anchor="w", padx=10)
        ttk.Button(self, text="Паспорт питомца (.docx)", command=self.passport).pack(anchor="w", padx=10, pady=8)
        ttk.Button(self, text="График прививок (.xlsx)", command=self.xlsx).pack(anchor="w", padx=10, pady=4)
        ttk.Button(self, text="Направление на анализ (.pdf)", command=self.pdf).pack(anchor="w", padx=10, pady=4)
        self.info = ttk.Label(self, text="")
        self.info.pack(anchor="w", padx=10, pady=12)

    def _pet_id(self):
        key = self.pet_cb.get()
        return self.pet_map.get(key)

    def passport(self):
        pid = self._pet_id()
        if not pid:
            return
        try:
            path = generate_pet_passport(pid)
            self.info.config(text=f"Сохранено: {path}")
            os.startfile(path)
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def xlsx(self):
        pid = self._pet_id()
        try:
            path = generate_vaccination_schedule(pid)
            self.info.config(text=f"Сохранено: {path}")
            os.startfile(path)
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def pdf(self):
        pid = self._pet_id()
        if not pid:
            return
        try:
            path = generate_analysis_referral(pid)
            self.info.config(text=f"Сохранено: {path}")
            os.startfile(path)
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))


def main():
    try:
        from db.connection import test_connection

        test_connection()
    except Exception as e:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Нет подключения к БД",
            f"Не удалось подключиться к PostgreSQL.\n\n{e}\n\n"
            "Проверьте, что PostgreSQL запущен и выполнен:\n"
            "python db/init_db.py",
        )
        return
    app = VetApp()
    app.mainloop()


if __name__ == "__main__":
    main()
