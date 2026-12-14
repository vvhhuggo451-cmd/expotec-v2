import unittest

from app.models.contact import Contact
from app.repositories.contact_repository_interface import ContactRepository
from app.services.contact_service import ContactService
from app.services.contact_validator import ValidationError


class InMemoryContactRepository(ContactRepository):
    """Repositório falso: prova que o serviço depende só da abstração."""

    def __init__(self):
        self.items = {}
        self.next_id = 1

    def list_all(self, user_id=None):
        return sorted(
            (c for c in self.items.values() if c.owner_id == user_id),
            key=lambda c: c.name,
        )

    def list_by_group(self, group, user_id=None):
        return [c for c in self.list_all(user_id) if c.group == group]

    def search_by_name(self, name, user_id=None):
        return [c for c in self.list_all(user_id) if name.lower() in c.name.lower()]

    def get_by_id(self, contact_id, user_id=None):
        contact = self.items.get(contact_id)
        if contact is not None and contact.owner_id == user_id:
            return contact
        return None

    def find_by_email(self, email, user_id=None):
        return [c for c in self.items.values()
                if c.owner_id == user_id
                and c.email.strip().casefold() == email.strip().casefold()]

    def find_by_phone(self, phone, user_id=None):
        digits = "".join(filter(str.isdigit, phone))
        return [c for c in self.items.values()
                if c.owner_id == user_id
                and "".join(filter(str.isdigit, c.phone)) == digits]

    def create(self, contact):
        contact.id = self.next_id
        self.next_id += 1
        self.items[contact.id] = contact
        return contact

    def update(self, contact):
        if contact.id not in self.items:
            return False
        self.items[contact.id] = contact
        return True

    def delete(self, contact_id, user_id=None):
        contact = self.items.get(contact_id)
        if contact is None or contact.owner_id != user_id:
            return False
        return self.items.pop(contact_id, None) is not None


class ContactServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = ContactService(InMemoryContactRepository())
        self.maria = self.service.create_contact(
            "Maria", "(89) 99999-0000", "maria@email.com", "Amigos"
        )

    def test_create_returns_contact_with_id(self):
        self.assertEqual(self.maria.id, 1)

    def test_rejects_empty_fields(self):
        with self.assertRaises(ValidationError):
            self.service.create_contact("", "1", "a@b.co", "Amigos")

    def test_rejects_invalid_email(self):
        with self.assertRaises(ValidationError):
            self.service.create_contact("Ana", "1", "invalido", "Amigos")

    def test_rejects_unknown_group(self):
        with self.assertRaises(ValidationError):
            self.service.create_contact("Ana", "1", "a@b.co", "Inventado")

    def test_rejects_duplicate_phone_ignoring_format(self):
        with self.assertRaisesRegex(ValidationError, "telefone"):
            self.service.create_contact(
                "Ana", "89 999990000", "ana@email.com", "Amigos"
            )

    def test_rejects_duplicate_email_ignoring_case(self):
        with self.assertRaisesRegex(ValidationError, "e-mail"):
            self.service.create_contact(
                "Ana", "123", "MARIA@email.com", "Amigos"
            )

    def test_update_does_not_conflict_with_itself(self):
        self.assertTrue(self.service.update_contact(
            self.maria.id, "Maria S.", "(89) 99999-0000",
            "maria@email.com", "Trabalho",
        ))

    def test_search_requires_term(self):
        with self.assertRaises(ValidationError):
            self.service.search_contacts("  ")

    def test_delete(self):
        self.assertTrue(self.service.delete_contact(self.maria.id))
        self.assertFalse(self.service.delete_contact(self.maria.id))


if __name__ == "__main__":
    unittest.main()
