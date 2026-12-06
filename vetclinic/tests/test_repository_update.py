"""Модульный тест изменения данных владельца в репозитории."""
import uuid

from data.repository import Repository


def test_update_owner_changes_data():
    repo = Repository()
    phone = f"9{uuid.uuid4().hex[:9]}"
    created = repo.add_owner(
        {
            "full_name": "Тестов Т.Т.",
            "phone": phone,
            "email": "test@example.com",
            "address": "старый адрес",
        }
    )
    owner_id = created["owner_id"]
    try:
        updated = repo.update_owner(
            owner_id,
            {
                "full_name": "Тестов Изменённый",
                "phone": phone,
                "email": "new@example.com",
                "address": "новый адрес",
            },
        )
        assert updated is not None
        assert updated["full_name"] == "Тестов Изменённый"
        assert updated["address"] == "новый адрес"
        assert updated["email"] == "new@example.com"

        loaded = repo.get_owner(owner_id)
        assert loaded["full_name"] == "Тестов Изменённый"
    finally:
        repo.delete_owner(owner_id)
