from datetime import date, datetime

from pydantic import BaseModel


class Previsao(BaseModel):
    """Quantidade prevista de ocorrências para um bairro, categoria e mês.

    Attributes:
        bairro_id: Identificador do bairro.
        categoria: Código da categoria de ocorrência.
        mes: Mês para o qual a previsão foi feita.
        quantidade: Número de ocorrências previsto para o mês.
    """

    bairro_id: str
    categoria: str
    mes: date
    quantidade: int


class PrevisoesFilter(BaseModel):
    """Critérios para selecionar quais previsões consultar.

    Attributes:
        bairro_ids: Bairros a consultar. Vazio significa todos.
        categorias: Categorias a consultar. Vazio significa todas.
    """

    bairro_ids: list[str]
    categorias: list[str]


class ForecastPublication(BaseModel):
    """Informações sobre a execução do modelo que gerou as previsões.

    Attributes:
        run_id: Identificador da execução da previsão.
        gold_batch_id: Identificador da carga de dados usada como
            entrada do modelo.
        data_through: Último mês com dados observados usado pelo
            modelo.
        forecast_month: Mês previsto, sempre o seguinte a
            ``data_through``.
        model_name: Nome do modelo que gerou a previsão.
        model_alias: Apelido da versão do modelo usada (ex.:
            ``champion``).
        mlflow_run_id: Identificador da execução no MLflow.
        generated_at: Data e hora em que a previsão foi gerada.
    """

    run_id: str
    gold_batch_id: str
    data_through: datetime
    forecast_month: datetime
    model_name: str
    model_alias: str
    mlflow_run_id: str
    generated_at: datetime


class PrevisoesResult(BaseModel):
    """Resultado de uma consulta de previsões.

    Attributes:
        publication: Informações sobre a execução que gerou as
            previsões.
        items: Previsões encontradas para os critérios informados.
    """

    publication: ForecastPublication
    items: list[Previsao]
