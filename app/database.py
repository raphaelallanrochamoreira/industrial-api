"""
database.py
-----------
Configura a conexão com o PostgreSQL usando SQLAlchemy.

SessionLocal: sessão usada em cada requisição (abre e fecha automaticamente).
Base: classe base para todos os models (tabelas do banco).
get_db: função injetada nas rotas para fornecer a sessão do banco.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

# O engine é a conexão real com o PostgreSQL
engine = create_engine(DATABASE_URL)

# Cada requisição cria uma SessionLocal própria
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para herdar nos models
Base = declarative_base()


def get_db():
    """
    Dependency do FastAPI — injeta uma sessão do banco em cada rota.
    O 'finally' garante que a sessão seja fechada mesmo em caso de erro.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
