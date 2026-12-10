from typing import Literal

from pydantic import BaseModel


class Indicador(BaseModel):
    """Indicador socioeconômico usado no cálculo do IQV.

    Attributes:
        codigo: Código único do indicador (ex.:
            ``PCT_ALFABETIZACAO_15_MAIS``).
        nome: Nome legível do indicador.
        unidade: Unidade de medida do indicador (ex.:
            ``salários mínimos`` ou ``percentual``).
    """

    codigo: str
    nome: str
    unidade: str


class IndicadorValor(BaseModel):
    """Valor de um indicador socioeconômico em um bairro e ano.

    Attributes:
        bairro_id: Identificador do bairro.
        indicador: Código do indicador.
        ano: Ano de referência do valor.
        valor: Valor do indicador, na unidade definida para ele.
        tipo_estimativa: Origem do valor: ``observado`` (ano de censo),
            ``interpolado`` (entre dois censos) ou ``extrapolado``
            (fora do período dos censos).
    """

    bairro_id: str
    indicador: str
    ano: int
    valor: float
    tipo_estimativa: str


class IQV(BaseModel):
    """Índice de Qualidade de Vida (IQV) de um bairro em um ano.

    Attributes:
        bairro_id: Identificador do bairro.
        ano: Ano de referência do índice.
        valor: Valor do IQV, de 0 a 100. Quanto maior, melhor a
            qualidade de vida.
        tipo_estimativa: Origem do valor: ``observado``,
            ``interpolado`` ou ``extrapolado``.
    """

    bairro_id: str
    ano: int
    valor: float
    tipo_estimativa: str


class AnnualFilter(BaseModel):
    """Critérios comuns para consultar dados anuais por bairro.

    O período pode ser informado por uma lista de anos ou por um
    intervalo (``de`` e ``ate``), mas não pelos dois ao mesmo tempo.

    Attributes:
        bairro_id: Bairros a consultar. Vazio significa todos.
        anos: Anos específicos a consultar.
        de: Primeiro ano do intervalo, inclusive.
        ate: Último ano do intervalo, inclusive.
    """

    bairro_id: list[str]
    anos: list[int]
    de: int | None
    ate: int | None


class IndicadoresFilter(AnnualFilter):
    """Critérios para consultar valores de indicadores socioeconômicos.

    Attributes:
        indicadores: Códigos dos indicadores a consultar. Vazio
            significa todos.
    """

    indicadores: list[str]


class IQVFilter(AnnualFilter):
    """Critérios para consultar o IQV dos bairros.

    Attributes:
        ordem: Ordenação do IQV dentro de cada ano: ``asc`` (menor
            primeiro) ou ``desc`` (maior primeiro).
    """

    ordem: Literal['asc', 'desc'] = 'desc'
