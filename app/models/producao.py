"""
models/producao.py
------------------
Define as tabelas do banco de dados usando SQLAlchemy ORM.

Cada classe = uma tabela no PostgreSQL.
Cada atributo Column = uma coluna.

SQLAlchemy cria as tabelas automaticamente ao rodar a aplicação
(via Base.metadata.create_all no main.py).
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class OrdemProducao(Base):
    """
    Tabela: ordens_producao
    Registra cada ordem de produção com os dados necessários
    para calcular OEE, disponibilidade, performance e qualidade.
    """
    __tablename__ = "ordens_producao"

    id = Column(Integer, primary_key=True, index=True)

    # Identificação
    maquina = Column(String(100), nullable=False, index=True)
    produto = Column(String(100), nullable=False)

    # Tempos (em minutos)
    tempo_planejado_min = Column(Float, nullable=False)   # Tempo total disponível
    tempo_operando_min = Column(Float, nullable=False)    # Tempo efetivamente produzindo

    # Produção
    pecas_produzidas = Column(Integer, nullable=False)    # Total produzido
    pecas_aprovadas = Column(Integer, nullable=False)     # Aprovado na qualidade
    ciclo_ideal_min = Column(Float, nullable=False)       # Tempo ideal por peça

    # Observações opcionais
    observacao = Column(Text, nullable=True)

    # Timestamp automático
    criado_em = Column(DateTime(timezone=True), server_default=func.now())


class Parada(Base):
    """
    Tabela: paradas
    Registra paradas de máquina (manutenção, setup, falta de material, etc).
    Usado para análise de disponibilidade e identificação de perdas.
    """
    __tablename__ = "paradas"

    id = Column(Integer, primary_key=True, index=True)

    maquina = Column(String(100), nullable=False, index=True)
    tipo = Column(String(100), nullable=False)            # Ex: "Manutenção", "Setup", "Falta de material"
    duracao_min = Column(Float, nullable=False)           # Duração da parada em minutos
    descricao = Column(Text, nullable=True)

    criado_em = Column(DateTime(timezone=True), server_default=func.now())
