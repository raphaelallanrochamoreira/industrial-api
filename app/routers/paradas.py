"""
routers/paradas.py
------------------
Rotas para registrar e consultar paradas de máquina.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.producao import Parada
from app.schemas.producao import ParadaCriar, ParadaResposta

router = APIRouter(prefix="/paradas", tags=["Paradas"])


@router.post("/", response_model=ParadaResposta, status_code=status.HTTP_201_CREATED)
def registrar_parada(parada: ParadaCriar, db: Session = Depends(get_db)):
    """
    Registra uma parada de máquina.

    Tipos comuns: Manutenção corretiva, Setup, Falta de material,
    Falta de operador, Ajuste de qualidade, etc.
    """
    nova_parada = Parada(**parada.model_dump())
    db.add(nova_parada)
    db.commit()
    db.refresh(nova_parada)
    return nova_parada


@router.get("/", response_model=List[ParadaResposta])
def listar_paradas(
    maquina: str = None,
    tipo: str = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Lista paradas. Filtra por máquina e/ou tipo se informado.
    """
    query = db.query(Parada)
    if maquina:
        query = query.filter(Parada.maquina == maquina)
    if tipo:
        query = query.filter(Parada.tipo.ilike(f"%{tipo}%"))
    return query.order_by(Parada.criado_em.desc()).offset(skip).limit(limit).all()


@router.get("/{parada_id}", response_model=ParadaResposta)
def buscar_parada(parada_id: int, db: Session = Depends(get_db)):
    parada = db.query(Parada).filter(Parada.id == parada_id).first()
    if not parada:
        raise HTTPException(status_code=404, detail="Parada não encontrada.")
    return parada
