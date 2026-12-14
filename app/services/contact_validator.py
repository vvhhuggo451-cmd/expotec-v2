import re

from app.models.contact_groups import DEFAULT_GROUPS


class ValidationError(ValueError):
    """Erro de validação de dados de contato, com mensagem exibível ao usuário."""


class ContactValidator:
    """Responsável apenas por limpar e validar o formato dos dados de um contato."""

    EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")

    def __init__(self, groups=DEFAULT_GROUPS):
        self.groups = tuple(groups)

    def clean_and_validate(self, name, phone, email, group):
        values = {
            "name": (name or "").strip(),
            "phone": (phone or "").strip(),
            "email": (email or "").strip(),
            "group": (group or "").strip(),
        }

        if not all(values.values()):
            raise ValidationError("Preencha todos os campos.")

        if not self.EMAIL_PATTERN.fullmatch(values["email"]):
            raise ValidationError("Informe um e-mail válido.")

        if not any(char.isdigit() for char in values["phone"]):
            raise ValidationError("Informe um telefone válido.")

        if values["group"] not in self.groups:
            raise ValidationError("Selecione um grupo válido.")

        return values
