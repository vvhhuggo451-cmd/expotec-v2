from app.models.contact import Contact
from app.repositories.contact_repository_interface import ContactRepository
from app.services.contact_validator import ContactValidator, ValidationError


class ContactService:

    def __init__(
        self,
        repository: ContactRepository,
        validator: ContactValidator | None = None,
    ):
        self.repository = repository
        self.validator = validator or ContactValidator()

    def _validate_unique(self, phone, email, exclude_id=None, user_id=None):
        def taken_by_another(contacts):
            return any(c.id != exclude_id for c in contacts)

        if taken_by_another(self.repository.find_by_phone(phone, user_id)):
            raise ValidationError("Este telefone já está cadastrado.")

        if taken_by_another(self.repository.find_by_email(email, user_id)):
            raise ValidationError("Este e-mail já está cadastrado.")

    def list_groups(self):
        return self.validator.groups

    def list_contacts(self, group=None, user_id=None):
        if group:
            return self.repository.list_by_group(group, user_id)
        return self.repository.list_all(user_id)

    def search_contacts(self, name, user_id=None):
        name = (name or "").strip()

        if not name:
            raise ValidationError(
                "Digite um nome para pesquisar."
            )

        return self.repository.search_by_name(name, user_id)

    def get_contact(self, contact_id, user_id=None):
        return self.repository.get_by_id(contact_id, user_id)

    def create_contact(self, name, phone, email, group, user_id=None):
        values = self.validator.clean_and_validate(
            name, phone, email, group
        )

        self._validate_unique(
            values["phone"],
            values["email"],
            user_id=user_id,
        )

        contact = Contact(id=None, owner_id=user_id, **values)
        return self.repository.create(contact)

    def update_contact(
        self, contact_id, name, phone, email, group, user_id=None
    ):
        values = self.validator.clean_and_validate(
            name, phone, email, group
        )

        self._validate_unique(
            values["phone"],
            values["email"],
            exclude_id=contact_id,
            user_id=user_id,
        )

        contact = Contact(
            id=contact_id,
            owner_id=user_id,
            **values,
        )
        return self.repository.update(contact)

    def delete_contact(self, contact_id, user_id=None):
        return self.repository.delete(contact_id, user_id)
