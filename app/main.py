"""
main.py
-------
Ponto de entrada da aplicação FastAPI.

Aqui configuramos:
- Metadados da API (título, descrição, versão)
- Criação automática das tabelas no banco
- Registro dos routers (ordens, paradas, indicadores)
- Rota raiz de health check
"""

from fastapi import FastAPI
from app.database import engine
from app.models.producao import OrdemProducao, Parada  # noqa: F401 — necessário para criar as tabelas
from app.database import Base
from app.routers import ordens, paradas, indicadores

# Cria as tabelas no banco automaticamente se não existirem
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Industrial Process API",
    description="""
API REST para análise de processos industriais.

## Funcionalidades

- 📋 **Ordens de Produção** — registre e consulte ordens com dados de tempo e qualidade
- 🛑 **Paradas** — registre paradas de máquina por tipo e duração
- 📊 **Indicadores** — calcule OEE, disponibilidade, performance e qualidade automaticamente

## OEE

**OEE = Disponibilidade × Performance × Qualidade**

| Classificação | OEE |
|---|---|
| Excelente (World Class) | ≥ 85% |
| Bom | 70% – 85% |
| Regular | 50% – 70% |
| Crítico | < 50% |
    """,
    version="1.0.0",
    contact={
        "name": "Raphael Moreira",
        "url": "https://linkedin.com/in/raphaelmoreira95",
    },
)

# Registra os routers
app.include_router(ordens.router)
app.include_router(paradas.router)
app.include_router(indicadores.router)


@app.get("/", tags=["Health Check"])
def health_check():
    """Verifica se a API está rodando."""
    return {"status": "online", "mensagem": "Industrial Process API funcionando."}
