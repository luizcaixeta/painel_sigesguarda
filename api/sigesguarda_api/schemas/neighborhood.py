from pydantic import BaseModel, JsonValue


class Bairro(BaseModel):
    """Bairro de Curitiba.

    Attributes:
        id: Identificador único do bairro, em formato slug (ex.:
            ``alto-da-xv``).
        nome: Nome legível do bairro (ex.: ``Alto da XV``).
    """

    id: str
    nome: str


class BairroGeometry(BaseModel):
    """Bairro de Curitiba com o contorno do seu território, para mapas.

    Attributes:
        id: Identificador único do bairro, em formato slug.
        nome: Nome legível do bairro.
        geometry: Contorno do bairro em GeoJSON (``Polygon`` ou
            ``MultiPolygon``), com coordenadas em longitude/latitude.
    """

    id: str
    nome: str
    geometry: JsonValue
