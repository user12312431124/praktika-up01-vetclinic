"""Модульный тест сущности Owner."""
from models.entities import Owner


def test_owner_to_dict():
    owner = Owner(
        full_name="Иванов И.И.",
        phone="123-45-67",
        email="ivanov@mail.ru",
        address="ул. Ветеринарная, д. 1",
        owner_id=1,
    )
    data = owner.to_dict()
    assert data["full_name"] == "Иванов И.И."
    assert data["phone"] == "123-45-67"
    assert data["owner_id"] == 1
    assert data["email"] == "ivanov@mail.ru"
