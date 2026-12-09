from datetime import date, datetime

from pydantic import BaseModel


class Ocorrencia(BaseModel):
    """Total de ocorrências registradas em um bairro, categoria e mês.

    Attributes:
        bairro_id: Identificador do bairro.
        categoria: Código da categoria de ocorrência.
        mes: Mês de referência da contagem.
        quantidade: Número de ocorrências registradas no mês. Zero
            indica que não houve ocorrências.
    """

    bairro_id: str
    categoria: str
    mes: date
    quantidade: int


class OcorrenciasFilter(BaseModel):
    """Critérios para selecionar quais ocorrências consultar.

    O período pode ser informado por uma lista de meses ou por um
    intervalo (``de`` e ``ate``), mas não pelos dois ao mesmo tempo.

    Attributes:
        bairro_ids: Bairros a consultar. Vazio significa todos.
        categorias: Categorias a consultar. Vazio significa todas.
        meses: Meses específicos a consultar, não necessariamente
            consecutivos.
        de: Primeiro mês do intervalo, inclusive.
        ate: Último mês do intervalo, inclusive.
    """

    bairro_ids: list[str]
    categorias: list[str]
    meses: list[date]
    de: datetime | None
    ate: datetime | None


class CurrentBatch(BaseModel):
    """Carga de dados atualmente vigente.

    Attributes:
        id: Identificador da carga.
        data_through: Último mês coberto pelos dados da carga.
    """

    id: str
    data_through: datetime


class OcorrenciasResult(BaseModel):
    """Resultado de uma consulta de ocorrências.

    Attributes:
        data_through: Último mês com dados disponíveis.
        items: Ocorrências encontradas para os critérios informados.
    """

    data_through: datetime
    items: list[Ocorrencia]
