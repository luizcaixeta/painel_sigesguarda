from pydantic import BaseModel


class Categoria(BaseModel):
    """Categoria de ocorrência atendida pela Guarda Municipal.

    Attributes:
        codigo: Código único da categoria (ex.: ``CRIME_PATRIMONIAL``).
        nome: Nome legível da categoria (ex.: ``Crime Patrimonial``).
    """

    codigo: str
    nome: str
