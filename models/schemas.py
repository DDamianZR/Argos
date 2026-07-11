from pydantic import BaseModel, Field


class Source(BaseModel):
    """Representa una fuente académica candidata encontrada durante la búsqueda."""

    authors: str = Field(description="Autores del documento, ej. 'Kumar, A. et al.'")
    year: int = Field(description="Año de publicación")
    title: str = Field(description="Título del documento")
    venue: str = Field(description="Revista o institución")
    url: str = Field(description="URL de acceso al documento")
    domain: str = Field(description="Dominio extraído de la URL")
    abstract: str = Field(default="", description="Resumen o abstract del documento")
    content: str = Field(default="", description="Contenido extendido o texto completo extraído")
    is_valid: bool = False
    rejection_reason: str | None = None


class Finding(BaseModel):
    """Un hallazgo individual extraído de la investigación, con su cita."""

    text: str = Field(description="2-4 oraciones describiendo el hallazgo, en tono conversacional")
    citation: str = Field(description="Cita corta en formato (Apellido, año)")


class FormattedSource(BaseModel):
    """Cita bibliográfica completa formateada para el reporte final."""

    full_citation: str = Field(description="Cita completa: Apellido, A. (año). Título. Revista. URL")


class ResearchReport(BaseModel):
    """Estructura de la respuesta del LLM en modo investigación."""

    de_que_va: str = Field(description="30-60 palabras, informal, sin tecnicismos")
    hallazgos: list[Finding] = Field(description="3-6 hallazgos clave")
    comparativa: str | None = Field(default=None, description="Tabla markdown si hay 2+ elementos comparables, o None")
    gaps: list[str] = Field(description="1-3 items con lo que todavía no está claro o debates activos")
    fuentes: list[FormattedSource]


class DebateReport(BaseModel):
    """Estructura de la respuesta del LLM en modo debate."""

    tesis: str = Field(description="Reformula la tesis en una oración clara")
    evidencia: str = Field(description="Hallazgos a favor y en contra con citas")
    postura: str = Field(description="Postura clara usando el esquema de apoyo/contradicción/debate")
    puntos_debiles: str = Field(description="Un párrafo por lado detallando la debilidad de la postura")
    fuentes: list[FormattedSource]


class Decomposition(BaseModel):
    """Resultado de descomponer la pregunta principal en subpreguntas buscables."""

    normalized_question: str
    subquestions: list[str] = Field(description="3-5 subpreguntas específicas")
    queries_en: list[str] = Field(description="Traducción de subpreguntas al inglés para búsquedas")
