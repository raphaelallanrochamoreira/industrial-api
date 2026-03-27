"""
tests/test_api.py
-----------------
Testes automatizados usando pytest + httpx.

Esses testes usam um banco SQLite em memória (não precisam do PostgreSQL rodando).
Isso é uma prática padrão: testes isolados do ambiente de produção.

Para rodar: pytest tests/ -v
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db

# Banco em memória só para os testes
SQLALCHEMY_TEST_URL = "sqlite:///./test.db"
engine_test = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
SessionTest = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)


def override_get_db():
    db = SessionTest()
    try:
        yield db
    finally:
        db.close()


# Substitui a dependência do banco pelos testes
app.dependency_overrides[get_db] = override_get_db
Base.metadata.create_all(bind=engine_test)

client = TestClient(app)


# ─── Health Check ─────────────────────────────────────────────────────────────

def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "online"


# ─── Ordens ───────────────────────────────────────────────────────────────────

def test_criar_ordem():
    response = client.post("/ordens/", json={
        "maquina": "Prensa-01",
        "produto": "Flange-A",
        "tempo_planejado_min": 480,
        "tempo_operando_min": 410,
        "pecas_produzidas": 200,
        "pecas_aprovadas": 192,
        "ciclo_ideal_min": 2.0
    })
    assert response.status_code == 201
    data = response.json()
    assert data["maquina"] == "Prensa-01"
    assert data["pecas_aprovadas"] == 192


def test_listar_ordens():
    response = client.get("/ordens/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_buscar_ordem_inexistente():
    response = client.get("/ordens/9999")
    assert response.status_code == 404


def test_validacao_aprovadas_maior_que_produzidas():
    response = client.post("/ordens/", json={
        "maquina": "Torno-01",
        "produto": "Eixo-B",
        "tempo_planejado_min": 240,
        "tempo_operando_min": 200,
        "pecas_produzidas": 100,
        "pecas_aprovadas": 110,  # inválido — maior que produzidas
        "ciclo_ideal_min": 2.0
    })
    assert response.status_code == 422


# ─── Paradas ──────────────────────────────────────────────────────────────────

def test_registrar_parada():
    response = client.post("/paradas/", json={
        "maquina": "Prensa-01",
        "tipo": "Manutenção corretiva",
        "duracao_min": 45,
        "descricao": "Troca de correia"
    })
    assert response.status_code == 201
    assert response.json()["tipo"] == "Manutenção corretiva"


def test_listar_paradas():
    response = client.get("/paradas/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


# ─── Indicadores ──────────────────────────────────────────────────────────────

def test_oee_sem_dados():
    response = client.get("/indicadores/oee?maquina=Maquina-Inexistente&data_inicio=2024-01-01&data_fim=2024-01-31")
    assert response.status_code == 404


def test_data_invalida():
    response = client.get("/indicadores/oee?maquina=Prensa-01&data_inicio=2024-02-01&data_fim=2024-01-01")
    assert response.status_code == 400
