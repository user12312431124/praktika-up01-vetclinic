"""Классы сущностей предметной области."""
from dataclasses import dataclass, asdict
from datetime import date, datetime
from typing import Optional, Any


def _serialize(value: Any) -> Any:
    if isinstance(value, (date, datetime)):
        return value.isoformat(sep=" ", timespec="minutes") if isinstance(value, datetime) else value.isoformat()
    return value


@dataclass
class Owner:
    full_name: str
    phone: str
    email: Optional[str] = None
    address: Optional[str] = None
    owner_id: Optional[int] = None

    def to_dict(self) -> dict:
        return {k: _serialize(v) for k, v in asdict(self).items()}


@dataclass
class Pet:
    owner_id: int
    name: str
    species: str
    gender: str
    breed: Optional[str] = None
    birth_date: Optional[date] = None
    color: Optional[str] = None
    coat_marks: Optional[str] = None
    stamp: Optional[str] = None
    chip_number: Optional[str] = None
    pet_id: Optional[int] = None

    def to_dict(self) -> dict:
        return {k: _serialize(v) for k, v in asdict(self).items()}


@dataclass
class Appointment:
    pet_id: int
    doctor_id: int
    appointment_date: datetime
    reason: str
    diagnosis: Optional[str] = None
    status: str = "Запланирован"
    price: float = 0
    paid: bool = False
    appointment_id: Optional[int] = None

    def to_dict(self) -> dict:
        return {k: _serialize(v) for k, v in asdict(self).items()}


@dataclass
class Vaccination:
    pet_id: int
    vaccine_id: int
    vaccination_date: date
    batch_number: Optional[str] = None
    appointment_id: Optional[int] = None
    next_due_date: Optional[date] = None
    price: float = 0
    paid: bool = False
    vaccination_id: Optional[int] = None

    def to_dict(self) -> dict:
        return {k: _serialize(v) for k, v in asdict(self).items()}
