"""Класс доступа к данным (CRUD + поиск + импорт)."""
from __future__ import annotations

import csv
from datetime import datetime, date
from decimal import Decimal
from typing import Any, Optional

from db.connection import db_cursor


def _num(value: Any) -> float:
    if value is None:
        return 0.0
    if isinstance(value, Decimal):
        return float(value)
    return float(value)


def _row(row: Optional[dict]) -> Optional[dict]:
    if not row:
        return None
    result = dict(row)
    for key, value in list(result.items()):
        if isinstance(value, Decimal):
            result[key] = float(value)
        elif isinstance(value, datetime):
            result[key] = value.isoformat(sep=" ", timespec="minutes")
        elif isinstance(value, date):
            result[key] = value.isoformat()
    return result


def _rows(rows) -> list[dict]:
    return [_row(r) for r in rows]


class Repository:
    # ----- Owners -----
    def list_owners(self, search: str = "") -> list[dict]:
        sql = """
            SELECT * FROM owners
            WHERE (%s = '' OR full_name ILIKE %s OR phone ILIKE %s OR COALESCE(address,'') ILIKE %s)
            ORDER BY owner_id
        """
        pattern = f"%{search}%"
        with db_cursor() as cur:
            cur.execute(sql, (search, pattern, pattern, pattern))
            return _rows(cur.fetchall())

    def get_owner(self, owner_id: int) -> Optional[dict]:
        with db_cursor() as cur:
            cur.execute("SELECT * FROM owners WHERE owner_id = %s", (owner_id,))
            return _row(cur.fetchone())

    def add_owner(self, data: dict) -> dict:
        with db_cursor() as cur:
            cur.execute(
                """
                INSERT INTO owners (full_name, phone, email, address)
                VALUES (%s, %s, %s, %s)
                RETURNING *
                """,
                (data["full_name"], data["phone"], data.get("email"), data.get("address")),
            )
            return _row(cur.fetchone())

    def update_owner(self, owner_id: int, data: dict) -> Optional[dict]:
        with db_cursor() as cur:
            cur.execute(
                """
                UPDATE owners
                   SET full_name = %s, phone = %s, email = %s, address = %s
                 WHERE owner_id = %s
             RETURNING *
                """,
                (data["full_name"], data["phone"], data.get("email"), data.get("address"), owner_id),
            )
            return _row(cur.fetchone())

    def delete_owner(self, owner_id: int) -> bool:
        with db_cursor() as cur:
            cur.execute("DELETE FROM owners WHERE owner_id = %s", (owner_id,))
            return cur.rowcount > 0

    def import_owners_csv(self, path: str) -> int:
        count = 0
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.add_owner(
                    {
                        "full_name": row.get("full_name") or row.get("ФИО") or row.get("fio"),
                        "phone": row.get("phone") or row.get("Телефон") or row.get("телефон"),
                        "email": row.get("email") or row.get("Email") or None,
                        "address": row.get("address") or row.get("Адрес") or row.get("адрес") or None,
                    }
                )
                count += 1
        return count

    # ----- Pets -----
    def list_pets(self, search: str = "") -> list[dict]:
        sql = """
            SELECT p.*, o.full_name AS owner_name, o.phone AS owner_phone, o.address AS owner_address
              FROM pets p
              JOIN owners o ON o.owner_id = p.owner_id
             WHERE (%s = '' OR p.name ILIKE %s OR p.species ILIKE %s OR o.full_name ILIKE %s
                    OR COALESCE(p.breed,'') ILIKE %s)
             ORDER BY p.pet_id
        """
        pattern = f"%{search}%"
        with db_cursor() as cur:
            cur.execute(sql, (search, pattern, pattern, pattern, pattern))
            return _rows(cur.fetchall())

    def get_pet(self, pet_id: int) -> Optional[dict]:
        with db_cursor() as cur:
            cur.execute(
                """
                SELECT p.*, o.full_name AS owner_name, o.phone AS owner_phone,
                       o.address AS owner_address, o.email AS owner_email
                  FROM pets p
                  JOIN owners o ON o.owner_id = p.owner_id
                 WHERE p.pet_id = %s
                """,
                (pet_id,),
            )
            return _row(cur.fetchone())

    def add_pet(self, data: dict) -> dict:
        with db_cursor() as cur:
            cur.execute(
                """
                INSERT INTO pets
                    (owner_id, name, species, breed, gender, birth_date, color, coat_marks, stamp, chip_number)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                RETURNING *
                """,
                (
                    data["owner_id"],
                    data["name"],
                    data["species"],
                    data.get("breed"),
                    data["gender"],
                    data.get("birth_date") or None,
                    data.get("color"),
                    data.get("coat_marks"),
                    data.get("stamp"),
                    data.get("chip_number") or None,
                ),
            )
            return _row(cur.fetchone())

    def update_pet(self, pet_id: int, data: dict) -> Optional[dict]:
        with db_cursor() as cur:
            cur.execute(
                """
                UPDATE pets
                   SET owner_id = %s, name = %s, species = %s, breed = %s, gender = %s,
                       birth_date = %s, color = %s, coat_marks = %s, stamp = %s, chip_number = %s
                 WHERE pet_id = %s
             RETURNING *
                """,
                (
                    data["owner_id"],
                    data["name"],
                    data["species"],
                    data.get("breed"),
                    data["gender"],
                    data.get("birth_date") or None,
                    data.get("color"),
                    data.get("coat_marks"),
                    data.get("stamp"),
                    data.get("chip_number") or None,
                    pet_id,
                ),
            )
            return _row(cur.fetchone())

    def delete_pet(self, pet_id: int) -> bool:
        with db_cursor() as cur:
            cur.execute("DELETE FROM pets WHERE pet_id = %s", (pet_id,))
            return cur.rowcount > 0

    # ----- Doctors -----
    def list_doctors(self, only_active: bool = True) -> list[dict]:
        with db_cursor() as cur:
            if only_active:
                cur.execute("SELECT * FROM doctors WHERE is_active ORDER BY doctor_id")
            else:
                cur.execute("SELECT * FROM doctors ORDER BY doctor_id")
            return _rows(cur.fetchall())

    # ----- Appointments -----
    def list_appointments(self, search: str = "") -> list[dict]:
        sql = """
            SELECT a.*, p.name AS pet_name, d.full_name AS doctor_name, o.full_name AS owner_name
              FROM appointments a
              JOIN pets p ON p.pet_id = a.pet_id
              JOIN owners o ON o.owner_id = p.owner_id
              JOIN doctors d ON d.doctor_id = a.doctor_id
             WHERE (%s = '' OR p.name ILIKE %s OR o.full_name ILIKE %s
                    OR d.full_name ILIKE %s OR a.reason ILIKE %s OR a.status ILIKE %s)
             ORDER BY a.appointment_date DESC
        """
        pattern = f"%{search}%"
        with db_cursor() as cur:
            cur.execute(sql, (search, pattern, pattern, pattern, pattern, pattern))
            return _rows(cur.fetchall())

    def add_appointment(self, data: dict) -> dict:
        with db_cursor() as cur:
            cur.execute(
                """
                INSERT INTO appointments
                    (pet_id, doctor_id, appointment_date, reason, diagnosis, status, price, paid)
                VALUES (%s,%s,%s,%s,%s,%s,COALESCE(%s,0),COALESCE(%s,FALSE))
                RETURNING *
                """,
                (
                    data["pet_id"],
                    data["doctor_id"],
                    data["appointment_date"],
                    data["reason"],
                    data.get("diagnosis"),
                    data.get("status") or "Запланирован",
                    data.get("price") or 0,
                    data.get("paid") or False,
                ),
            )
            return _row(cur.fetchone())

    def update_appointment(self, appointment_id: int, data: dict) -> Optional[dict]:
        with db_cursor() as cur:
            cur.execute(
                """
                UPDATE appointments
                   SET pet_id = %s, doctor_id = %s, appointment_date = %s, reason = %s,
                       diagnosis = %s, status = %s, price = %s, paid = %s
                 WHERE appointment_id = %s
             RETURNING *
                """,
                (
                    data["pet_id"],
                    data["doctor_id"],
                    data["appointment_date"],
                    data["reason"],
                    data.get("diagnosis"),
                    data.get("status") or "Запланирован",
                    data.get("price") or 0,
                    data.get("paid") or False,
                    appointment_id,
                ),
            )
            return _row(cur.fetchone())

    def get_appointment(self, appointment_id: int) -> Optional[dict]:
        with db_cursor() as cur:
            cur.execute(
                """
                SELECT a.*, p.name AS pet_name, d.full_name AS doctor_name
                  FROM appointments a
                  JOIN pets p ON p.pet_id = a.pet_id
                  JOIN doctors d ON d.doctor_id = a.doctor_id
                 WHERE a.appointment_id = %s
                """,
                (appointment_id,),
            )
            return _row(cur.fetchone())

    def delete_appointment(self, appointment_id: int) -> bool:
        with db_cursor() as cur:
            cur.execute("DELETE FROM appointments WHERE appointment_id = %s", (appointment_id,))
            return cur.rowcount > 0

    # ----- Vaccines / Vaccinations -----
    def list_vaccines(self) -> list[dict]:
        with db_cursor() as cur:
            cur.execute("SELECT * FROM vaccines ORDER BY vaccine_id")
            return _rows(cur.fetchall())

    def list_vaccinations(self, pet_id: Optional[int] = None, search: str = "") -> list[dict]:
        sql = """
            SELECT v.*, p.name AS pet_name, vac.name AS vaccine_name, vac.price AS vaccine_price
              FROM vaccinations v
              JOIN pets p ON p.pet_id = v.pet_id
              JOIN vaccines vac ON vac.vaccine_id = v.vaccine_id
             WHERE (%s IS NULL OR v.pet_id = %s)
               AND (%s = '' OR p.name ILIKE %s OR vac.name ILIKE %s)
             ORDER BY v.vaccination_date DESC
        """
        pattern = f"%{search}%"
        with db_cursor() as cur:
            cur.execute(sql, (pet_id, pet_id, search, pattern, pattern))
            return _rows(cur.fetchall())

    def get_vaccination(self, vaccination_id: int) -> Optional[dict]:
        with db_cursor() as cur:
            cur.execute(
                """
                SELECT v.*, p.name AS pet_name, vac.name AS vaccine_name
                  FROM vaccinations v
                  JOIN pets p ON p.pet_id = v.pet_id
                  JOIN vaccines vac ON vac.vaccine_id = v.vaccine_id
                 WHERE v.vaccination_id = %s
                """,
                (vaccination_id,),
            )
            return _row(cur.fetchone())

    def add_vaccination(self, data: dict) -> dict:
        with db_cursor() as cur:
            cur.execute(
                """
                INSERT INTO vaccinations
                    (pet_id, appointment_id, vaccine_id, batch_number, vaccination_date, price, paid)
                VALUES (%s,%s,%s,%s,%s,COALESCE(%s,0),COALESCE(%s,FALSE))
                RETURNING *
                """,
                (
                    data["pet_id"],
                    data.get("appointment_id") or None,
                    data["vaccine_id"],
                    data.get("batch_number"),
                    data.get("vaccination_date") or date.today(),
                    data.get("price") or 0,
                    data.get("paid") or False,
                ),
            )
            return _row(cur.fetchone())

    def update_vaccination(self, vaccination_id: int, data: dict) -> Optional[dict]:
        with db_cursor() as cur:
            cur.execute(
                """
                UPDATE vaccinations
                   SET pet_id = %s,
                       appointment_id = %s,
                       vaccine_id = %s,
                       batch_number = %s,
                       vaccination_date = %s,
                       next_due_date = %s,
                       price = %s,
                       paid = %s
                 WHERE vaccination_id = %s
             RETURNING *
                """,
                (
                    data["pet_id"],
                    data.get("appointment_id") or None,
                    data["vaccine_id"],
                    data.get("batch_number"),
                    data.get("vaccination_date") or date.today(),
                    data.get("next_due_date") or None,
                    data.get("price") or 0,
                    data.get("paid") or False,
                    vaccination_id,
                ),
            )
            return _row(cur.fetchone())

    def delete_vaccination(self, vaccination_id: int) -> bool:
        with db_cursor() as cur:
            cur.execute("DELETE FROM vaccinations WHERE vaccination_id = %s", (vaccination_id,))
            return cur.rowcount > 0

    # ----- Billing -----
    def get_pet_billing(self, pet_id: Optional[int] = None) -> list[dict]:
        if pet_id:
            with db_cursor() as cur:
                cur.execute("SELECT * FROM v_pet_billing WHERE pet_id = %s", (pet_id,))
                return _rows(cur.fetchall())
        with db_cursor() as cur:
            cur.execute("SELECT * FROM v_pet_billing ORDER BY pet_id")
            return _rows(cur.fetchall())

    def calculate_visit_cost(self, doctor_id: int) -> float:
        with db_cursor() as cur:
            cur.execute("SELECT visit_price FROM doctors WHERE doctor_id = %s", (doctor_id,))
            row = cur.fetchone()
            return _num(row["visit_price"] if row else 0)

    def calculate_vaccination_cost(self, vaccine_id: int) -> float:
        with db_cursor() as cur:
            cur.execute("SELECT price FROM vaccines WHERE vaccine_id = %s", (vaccine_id,))
            row = cur.fetchone()
            return _num(row["price"] if row else 0)


repo = Repository()
