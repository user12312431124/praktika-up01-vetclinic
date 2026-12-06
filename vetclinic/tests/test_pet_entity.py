"""Модульный тест сущности Pet."""
from datetime import date

from models.entities import Pet


def test_pet_to_dict_serializes_birth_date():
    pet = Pet(
        owner_id=1,
        name="Дина",
        species="собака",
        gender="Самка",
        breed="метис",
        birth_date=date(2007, 10, 10),
        color="палевый с черным",
        pet_id=1,
    )
    data = pet.to_dict()
    assert data["name"] == "Дина"
    assert data["birth_date"] == "2007-10-10"
    assert data["gender"] == "Самка"
