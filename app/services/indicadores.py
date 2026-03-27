"""
services/indicadores.py
------------------------
Toda a lógica de negócio fica aqui — separada das rotas.

Isso é uma boa prática: as rotas só recebem/devolvem dados,
os services calculam e processam.

Fórmulas OEE:
  Disponibilidade = Tempo Operando / Tempo Planejado
  Performance     = (Peças Produzidas × Ciclo Ideal) / Tempo Operando
  Qualidade       = Peças Aprovadas / Peças Produzidas
  OEE             = Disponibilidade × Performance × Qualidade
"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date
from app.models.producao import OrdemProducao, Parada
from app.schemas.producao import IndicadorOEE, ResumoIndicadores


def classificar_oee(oee: float) -> str:
    """
    Classifica o OEE conforme benchmarks industriais padrão.
    World class = acima de 85%.
    """
    if oee >= 0.85:
        return "Excelente (World Class)"
    elif oee >= 0.70:
        return "Bom"
    elif oee >= 0.50:
        return "Regular"
    else:
        return "Crítico"


def calcular_oee(
    db: Session,
    maquina: str,
    data_inicio: date,
    data_fim: date
) -> IndicadorOEE:
    """
    Busca todas as ordens da máquina no período e calcula o OEE consolidado.
    """
    ordens = (
        db.query(OrdemProducao)
        .filter(
            OrdemProducao.maquina == maquina,
            func.date(OrdemProducao.criado_em) >= data_inicio,
            func.date(OrdemProducao.criado_em) <= data_fim,
        )
        .all()
    )

    if not ordens:
        raise ValueError(f"Nenhuma ordem encontrada para '{maquina}' no período informado.")

    # Soma os totais de todas as ordens do período
    total_planejado = sum(o.tempo_planejado_min for o in ordens)
    total_operando = sum(o.tempo_operando_min for o in ordens)
    total_produzidas = sum(o.pecas_produzidas for o in ordens)
    total_aprovadas = sum(o.pecas_aprovadas for o in ordens)
    ciclo_ideal = ordens[0].ciclo_ideal_min  # Usa o ciclo ideal da primeira ordem

    # Cálculos
    disponibilidade = total_operando / total_planejado
    performance = (total_produzidas * ciclo_ideal) / total_operando
    performance = min(performance, 1.0)  # Performance não pode passar de 100%
    qualidade = total_aprovadas / total_produzidas
    oee = disponibilidade * performance * qualidade

    return IndicadorOEE(
        maquina=maquina,
        periodo=f"{data_inicio} a {data_fim}",
        disponibilidade=round(disponibilidade, 4),
        performance=round(performance, 4),
        qualidade=round(qualidade, 4),
        oee=round(oee, 4),
        oee_percentual=f"{oee * 100:.1f}%",
        classificacao=classificar_oee(oee),
        total_ordens=len(ordens),
    )


def calcular_resumo(
    db: Session,
    maquina: str,
    data_inicio: date,
    data_fim: date
) -> ResumoIndicadores:
    """
    Retorna um resumo completo: OEE + totais de produção + paradas.
    """
    ordens = (
        db.query(OrdemProducao)
        .filter(
            OrdemProducao.maquina == maquina,
            func.date(OrdemProducao.criado_em) >= data_inicio,
            func.date(OrdemProducao.criado_em) <= data_fim,
        )
        .all()
    )

    if not ordens:
        raise ValueError(f"Nenhuma ordem encontrada para '{maquina}' no período informado.")

    paradas = (
        db.query(Parada)
        .filter(
            Parada.maquina == maquina,
            func.date(Parada.criado_em) >= data_inicio,
            func.date(Parada.criado_em) <= data_fim,
        )
        .all()
    )

    total_planejado = sum(o.tempo_planejado_min for o in ordens)
    total_operando = sum(o.tempo_operando_min for o in ordens)
    total_produzidas = sum(o.pecas_produzidas for o in ordens)
    total_aprovadas = sum(o.pecas_aprovadas for o in ordens)
    total_paradas = sum(p.duracao_min for p in paradas)
    ciclo_ideal = ordens[0].ciclo_ideal_min

    disponibilidade = total_operando / total_planejado
    performance = min((total_produzidas * ciclo_ideal) / total_operando, 1.0)
    qualidade = total_aprovadas / total_produzidas
    oee = disponibilidade * performance * qualidade

    return ResumoIndicadores(
        maquina=maquina,
        periodo=f"{data_inicio} a {data_fim}",
        total_ordens=len(ordens),
        total_pecas_produzidas=total_produzidas,
        total_pecas_aprovadas=total_aprovadas,
        total_tempo_planejado_min=round(total_planejado, 2),
        total_tempo_operando_min=round(total_operando, 2),
        total_paradas_min=round(total_paradas, 2),
        disponibilidade=round(disponibilidade, 4),
        performance=round(performance, 4),
        qualidade=round(qualidade, 4),
        oee=round(oee, 4),
        oee_percentual=f"{oee * 100:.1f}%",
        classificacao=classificar_oee(oee),
    )
