"""
schemas/producao.py
-------------------
Schemas Pydantic — definem como os dados entram e saem da API.

Pydantic valida automaticamente os tipos e formatos.
Se o cliente mandar um campo errado, a API retorna erro 422 explicando o problema.

Padrão usado:
  - *Base: campos comuns
  - *Criar: campos aceitos na requisição (POST)
  - *Resposta: o que a API devolve (inclui id, timestamps, etc)
"""

from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional


# ─── Ordem de Produção ────────────────────────────────────────────────────────

class OrdemProducaoBase(BaseModel):
    maquina: str = Field(..., example="Prensa-01")
    produto: str = Field(..., example="Flange-A")
    tempo_planejado_min: float = Field(..., gt=0, example=480.0)
    tempo_operando_min: float = Field(..., gt=0, example=410.0)
    pecas_produzidas: int = Field(..., gt=0, example=200)
    pecas_aprovadas: int = Field(..., gt=0, example=192)
    ciclo_ideal_min: float = Field(..., gt=0, example=2.0)
    observacao: Optional[str] = Field(None, example="Troca de ferramenta no turno")

    @field_validator("pecas_aprovadas")
    @classmethod
    def aprovadas_nao_podem_superar_produzidas(cls, v, info):
        if "pecas_produzidas" in info.data and v > info.data["pecas_produzidas"]:
            raise ValueError("Peças aprovadas não podem ser maiores que peças produzidas.")
        return v

    @field_validator("tempo_operando_min")
    @classmethod
    def operando_nao_pode_superar_planejado(cls, v, info):
        if "tempo_planejado_min" in info.data and v > info.data["tempo_planejado_min"]:
            raise ValueError("Tempo operando não pode ser maior que tempo planejado.")
        return v


class OrdemProducaoCriar(OrdemProducaoBase):
    pass


class OrdemProducaoResposta(OrdemProducaoBase):
    id: int
    criado_em: datetime

    model_config = {"from_attributes": True}


# ─── Parada ───────────────────────────────────────────────────────────────────

class ParadaBase(BaseModel):
    maquina: str = Field(..., example="Prensa-01")
    tipo: str = Field(..., example="Manutenção corretiva")
    duracao_min: float = Field(..., gt=0, example=45.0)
    descricao: Optional[str] = Field(None, example="Quebra de correia")


class ParadaCriar(ParadaBase):
    pass


class ParadaResposta(ParadaBase):
    id: int
    criado_em: datetime

    model_config = {"from_attributes": True}


# ─── Indicadores ──────────────────────────────────────────────────────────────

class IndicadorOEE(BaseModel):
    maquina: str
    periodo: str
    disponibilidade: float = Field(..., description="0.0 a 1.0")
    performance: float = Field(..., description="0.0 a 1.0")
    qualidade: float = Field(..., description="0.0 a 1.0")
    oee: float = Field(..., description="0.0 a 1.0")
    oee_percentual: str
    classificacao: str = Field(..., description="Excelente / Bom / Regular / Crítico")
    total_ordens: int


class ResumoIndicadores(BaseModel):
    maquina: str
    periodo: str
    total_ordens: int
    total_pecas_produzidas: int
    total_pecas_aprovadas: int
    total_tempo_planejado_min: float
    total_tempo_operando_min: float
    total_paradas_min: float
    disponibilidade: float
    performance: float
    qualidade: float
    oee: float
    oee_percentual: str
    classificacao: str
