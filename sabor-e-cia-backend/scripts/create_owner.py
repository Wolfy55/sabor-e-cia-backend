from getpass import getpass

from sqlalchemy.exc import IntegrityError

from app.core.security import hash_password
from app.db.database import SessionLocal, prepare_database_schema
from app.models import OwnerAccount
from app.schemas.auth import OwnerLogin


def main() -> None:
    """Cria uma conta individual de proprietário sem expor a senha no terminal."""
    prepare_database_schema()
    username = input("Nome de usuário do proprietário: ").strip().lower()
    password = getpass("Senha (mínimo de 12 caracteres): ")
    confirmation = getpass("Confirme a senha: ")

    if len(password) < 12:
        raise SystemExit("A senha precisa ter pelo menos 12 caracteres.")
    if password != confirmation:
        raise SystemExit("As senhas não coincidem.")
    account_data = OwnerLogin(username=username, password=password)

    db = SessionLocal()
    try:
        if db.query(OwnerAccount).filter(OwnerAccount.username == account_data.username).first():
            raise SystemExit("Já existe uma conta para esse nome de usuário.")
        db.add(OwnerAccount(username=account_data.username, password_hash=hash_password(password)))
        db.commit()
        print("Conta de proprietário criada.")
    except IntegrityError:
        db.rollback()
        raise SystemExit("Já existe uma conta para esse nome de usuário.") from None
    finally:
        db.close()


if __name__ == "__main__":
    main()
