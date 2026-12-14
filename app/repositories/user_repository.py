import sqlite3

from app.models.user import User


class SQLiteUserRepository:
    def __init__(self, database_path: str):
        self.database_path = database_path

    def _connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize_database(self):
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    senha_hash TEXT NOT NULL
                )
            """)

    @staticmethod
    def _to_user(row):
        if row is None:
            return None
        return User(
            id=row["id"],
            name=row["nome"],
            email=row["email"],
            password_hash=row["senha_hash"],
        )

    def find_by_email(self, email: str):
        normalized = email.strip().casefold()
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM usuarios WHERE LOWER(TRIM(email)) = ?",
                (normalized,),
            ).fetchone()
        return self._to_user(row)

    def find_by_id(self, user_id: int):
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM usuarios WHERE id = ?",
                (user_id,),
            ).fetchone()
        return self._to_user(row)

    def create(self, name: str, email: str, password_hash: str):
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO usuarios (nome, email, senha_hash) VALUES (?, ?, ?)",
                (name, email, password_hash),
            )
            user_id = cursor.lastrowid
        return self.find_by_id(user_id)
