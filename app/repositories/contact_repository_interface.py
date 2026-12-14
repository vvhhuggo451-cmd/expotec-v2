from abc import ABC, abstractmethod

from app.models.contact import Contact


class ContactReader(ABC):
    """Contrato de consulta de contatos (somente leitura)."""

    @abstractmethod
    def list_all(self, user_id: int | None = None) -> list[Contact]: ...

    @abstractmethod
    def list_by_group(self, group: str, user_id: int | None = None) -> list[Contact]: ...

    @abstractmethod
    def search_by_name(self, name: str, user_id: int | None = None) -> list[Contact]: ...

    @abstractmethod
    def get_by_id(self, contact_id: int, user_id: int | None = None) -> Contact | None: ...

    @abstractmethod
    def find_by_email(self, email: str, user_id: int | None = None) -> list[Contact]: ...

    @abstractmethod
    def find_by_phone(self, phone: str, user_id: int | None = None) -> list[Contact]: ...


class ContactWriter(ABC):
    """Contrato de alteração de contatos (escrita)."""

    @abstractmethod
    def create(self, contact: Contact) -> Contact: ...

    @abstractmethod
    def update(self, contact: Contact) -> bool: ...

    @abstractmethod
    def delete(self, contact_id: int, user_id: int | None = None) -> bool: ...


class ContactRepository(ContactReader, ContactWriter, ABC):
    """Abstração completa da qual o serviço depende, sem conhecer SQLite."""
