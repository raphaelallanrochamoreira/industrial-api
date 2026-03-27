"""
routers/indicadores.py
-----------------------
Rotas para cálculo dos indicadores industriais (OEE, disponibilidade, resumo).

A lógica de cálculo fica no service — aqui só recebemos os parâmetros,
chamamos o service e devolvemos o resultado.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date

from app.database import get_db
from app.schemas.producao import IndicadorOEE, ResumoIndicadores
from app.services.indicadores import calcular_oee, calcular_resumo

router = APIRouter(prefix="/indicadores", tags=["Indicadores"])


@router.get("/oee", response_model=IndicadorOEE)
def oee(
    maquina: str = Query(..., example="Prensa-01"),
    data_inicio: date = Query(..., example="2024-01-01"),
    data_fim: date = Query(..., example="2024-01-31"),
    db: Session = Depends(get_db)
):
    """
    Calcula o OEE (Overall Equipment Effectiveness) de uma máquina no período.

    **OEE = Disponibilidade × Performance × Qualidade**

    - **Excelente (World Class):** OEE ≥ 85%
    - **Bom:** OEE entre 70% e 85%
    - **Regular:** OEE entre 50% e 70%
    - **Crítico:** OEE < 50%
    """
    if data_fim < data_inicio:
        raise HTTPException(status_code=400, detail="Data fim não pode ser anterior à data início.")
    try:
        return calcular_oee(db, maquina, data_inicio, data_fim)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/disponibilidade")
def disponibilidade(
    maquina: str = Query(..., example="Prensa-01"),
    data_inicio: date = Query(..., example="2024-01-01"),
    data_fim: date = Query(..., example="2024-01-31"),
    db: Session = Depends(get_db)
):
    """
    Retorna apenas o indicador de disponibilidade da máquina no período.

    **Disponibilidade = Tempo Operando / Tempo Planejado**
    """
    try:
        resultado = calcular_oee(db, maquina, data_inicio, data_fim)
        return {
            "maquina": maquina,
            "periodo": resultado.periodo,
            "disponibilidade": resultado.disponibilidade,
            "disponibilidade_percentual": f"{resultado.disponibilidade * 100:.1f}%"
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/resumo", response_model=ResumoIndicadores)
def resumo(
    maquina: str = Query(..., example="Prensa-01"),
    data_inicio: date = Query(..., example="2024-01-01"),
    data_fim: date = Query(..., example="2024-01-31"),
    db: Session = Depends(get_db)
):
    """
    Retorna um resumo completo dos indicadores do período:
    OEE + totais de produção + tempo de paradas registradas.
    """
    if data_fim < data_inicio:
        raise HTTPException(status_code=400, detail="Data fim não pode ser anterior à data início.")
    try:
        return calcular_resumo(db, maquina, data_inicio, data_fim)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
