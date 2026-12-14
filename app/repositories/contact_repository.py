import sqlite3

from app.models.contact import Contact
from app.repositories.contact_repository_interface import ContactRepository


class SQLiteContactRepository(ContactRepository):
    def __init__(self, database_path: str):
        self.database_path = database_path

    def _connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _to_contact(row):
        if row is None:
            return None
        return Contact(
            id=row["id"],
            name=row["nome"],
            phone=row["telefone"],
            email=row["email"],
            group=row["grupo"],
            owner_id=row["user_id"] if "user_id" in row.keys() else None,
        )

    def initialize_database(self):
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS contatos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    telefone TEXT NOT NULL,
                    email TEXT NOT NULL,
                    grupo TEXT NOT NULL,
                    user_id INTEGER
                )
            """)
            columns = {
                row["name"]
                for row in connection.execute("PRAGMA table_info(contatos)").fetchall()
            }
            if "user_id" not in columns:
                connection.execute("ALTER TABLE contatos ADD COLUMN user_id INTEGER")

    def list_all(self, user_id=None):
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM contatos WHERE user_id = ? ORDER BY nome",
                (user_id,),
            ).fetchall()
        return [self._to_contact(row) for row in rows]

    def list_by_group(self, group, user_id=None):
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM contatos WHERE user_id = ? AND grupo = ? ORDER BY nome",
                (user_id, group),
            ).fetchall()
        return [self._to_contact(row) for row in rows]

    def search_by_name(self, name, user_id=None):
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM contatos WHERE user_id = ? AND nome LIKE ? ORDER BY nome",
                (user_id, f"%{name}%"),
            ).fetchall()
        return [self._to_contact(row) for row in rows]

    def get_by_id(self, contact_id, user_id=None):
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM contatos WHERE id = ? AND user_id = ?",
                (contact_id, user_id),
            ).fetchone()
        return self._to_contact(row)

    def find_by_email(self, email, user_id=None):
        normalized = email.strip().casefold()
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM contatos WHERE user_id = ? AND LOWER(TRIM(email)) = ?",
                (user_id, normalized),
            ).fetchall()
        return [self._to_contact(row) for row in rows]

    def find_by_phone(self, phone, user_id=None):
        digits = "".join(filter(str.isdigit, phone))
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM contatos WHERE user_id = ?",
                (user_id,),
            ).fetchall()
        return [
            self._to_contact(row)
            for row in rows
            if "".join(filter(str.isdigit, row["telefone"])) == digits
        ]

    def create(self, contact):
        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO contatos (nome, telefone, email, grupo, user_id)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    contact.name,
                    contact.phone,
                    contact.email,
                    contact.group,
                    contact.owner_id,
                ),
            )
            new_id = cursor.lastrowid
        return self.get_by_id(new_id, contact.owner_id)

    def update(self, contact):
        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE contatos
                SET nome = ?, telefone = ?, email = ?, grupo = ?
                WHERE id = ? AND user_id = ?
                """,
                (
                    contact.name,
                    contact.phone,
                    contact.email,
                    contact.group,
                    contact.id,
                    contact.owner_id,
                ),
            )
        return cursor.rowcount > 0

    def delete(self, contact_id, user_id=None):
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM contatos WHERE id = ? AND user_id = ?",
                (contact_id, user_id),
            )
        return cursor.rowcount > 0
