from typing import Literal

from pydantic import BaseModel

from models.schemas import Source


class AgentState(BaseModel):
    """
    Representa el estado interno del agente durante la ejecución del grafo.
    Almacena toda la información recopilada en cada paso del proceso.
    """

    user_message: str
    mode: Literal["investigacion", "debate"] | None = None
    main_question: str = ""
    thesis: str = ""  # solo para debate
    subquestions: list[str] = []
    candidate_sources: list[Source] = []
    validated_sources: list[Source] = []
    evidence_map: dict[str, list[str]] = {}  # subquestion -> hallazgos
    confidence_level: Literal["alta", "media", "baja"] = "alta"
    gaps: list[str] = []
    retry_counts: dict[str, int] = {}  # source_url -> intentos
    search_retries: int = 0  # nº de veces que el validador ha reenviado el flujo al buscador
    final_report: str = ""
    review_feedback: str = ""
    review_retries: int = 0
