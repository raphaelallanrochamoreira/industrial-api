"""
routers/ordens.py
-----------------
Rotas para registrar e consultar ordens de produção.

Cada função é uma rota da API.
O 'db: Session = Depends(get_db)' injeta automaticamente
a sessão do banco — você não precisa abrir/fechar manualmente.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.producao import OrdemProducao
from app.schemas.producao import OrdemProducaoCriar, OrdemProducaoResposta

router = APIRouter(prefix="/ordens", tags=["Ordens de Produção"])


@router.post("/", response_model=OrdemProducaoResposta, status_code=status.HTTP_201_CREATED)
def criar_ordem(ordem: OrdemProducaoCriar, db: Session = Depends(get_db)):
    """
    Registra uma nova ordem de produção.

    Recebe os dados de produção (tempos, peças, ciclo ideal)
    e salva no banco para cálculo posterior dos indicadores.
    """
    nova_ordem = OrdemProducao(**ordem.model_dump())
    db.add(nova_ordem)
    db.commit()
    db.refresh(nova_ordem)
    return nova_ordem


@router.get("/", response_model=List[OrdemProducaoResposta])
def listar_ordens(
    maquina: str = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Lista ordens de produção. Filtra por máquina se informado.
    Suporta paginação via skip e limit.
    """
    query = db.query(OrdemProducao)
    if maquina:
        query = query.filter(OrdemProducao.maquina == maquina)
    return query.order_by(OrdemProducao.criado_em.desc()).offset(skip).limit(limit).all()


@router.get("/{ordem_id}", response_model=OrdemProducaoResposta)
def buscar_ordem(ordem_id: int, db: Session = Depends(get_db)):
    """
    Busca uma ordem específica pelo ID.
    Retorna 404 se não encontrada.
    """
    ordem = db.query(OrdemProducao).filter(OrdemProducao.id == ordem_id).first()
    if not ordem:
        raise HTTPException(status_code=404, detail="Ordem não encontrada.")
    return ordem


@router.delete("/{ordem_id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_ordem(ordem_id: int, db: Session = Depends(get_db)):
    """
    Remove uma ordem pelo ID.
    """
    ordem = db.query(OrdemProducao).filter(OrdemProducao.id == ordem_id).first()
    if not ordem:
        raise HTTPException(status_code=404, detail="Ordem não encontrada.")
    db.delete(ordem)
    db.commit()
