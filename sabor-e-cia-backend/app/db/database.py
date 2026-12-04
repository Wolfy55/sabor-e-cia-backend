import os
from pathlib import Path

from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./sabor_e_cia.db").strip()
# A few hosting dashboards still display Postgres URLs with the legacy scheme.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = "postgresql://" + DATABASE_URL.removeprefix("postgres://")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def prepare_database_schema() -> None:
    """Prepara as tabelas e preserva contas durante a troca de e-mail para nome de usuário."""
    inspector = inspect(engine)
    if inspector.has_table("owner_accounts"):
        columns = {column["name"] for column in inspector.get_columns("owner_accounts")}
        if "email" in columns and "username" not in columns:
            with engine.begin() as connection:
                connection.exec_driver_sql(
                    "ALTER TABLE owner_accounts RENAME COLUMN email TO username"
                )
    Base.metadata.create_all(bind=engine)
