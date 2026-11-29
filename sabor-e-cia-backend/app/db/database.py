from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Endereço do banco de dados
DATABASE_URL = "sqlite:///./sabor_e_cia.db"

# Configuração da conexão
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Gerenciador de conexões
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Classe base dos modelos
class Base(DeclarativeBase):
    pass

# Dependência para disponibilizar o banco nas rotas
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close