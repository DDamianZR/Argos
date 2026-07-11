import logging

from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field

import config
from state import AgentState

logger = logging.getLogger(__name__)


class ReviewResult(BaseModel):
    approved: bool = Field(
        description="True si el reporte es fiel a la evidencia real, sin alucinaciones ni citas ficticias. False si requiere correcciones."
    )
    feedback: str = Field(
        description="Si se rechaza, detalla exactamente qué afirmaciones o citas están mal y cómo corregirlas. Si se aprueba, breves comentarios de calidad."
    )


async def review_report(state: AgentState) -> dict:
    """
    Agente Revisor Crítico: Valida la veracidad del reporte comparándolo con la evidencia real.
    Detecta alucinaciones de citas o datos y decide si el reporte se aprueba o se devuelve al escritor.
    """
    logger.info("Iniciando nodo: review_report")

    # Si no hay fuentes validadas, no podemos contrastar mucho, pero el reporte debería indicar confianza baja.
    if not state.validated_sources:
        logger.warning("No hay fuentes validadas para auditar. Aprobando por defecto.")
        return {
            "review_feedback": "Aprobado por falta de fuentes para contrastar.",
            "review_retries": state.review_retries + 1,
        }

    try:
        # Construir contexto de fuentes
        sources_context = "\n".join(
            [f"- {s.authors} ({s.year}). {s.title}. URL: {s.url}" for s in state.validated_sources]
        )

        # Construir contexto de evidencia real
        evidence_list = []
        for q, findings in state.evidence_map.items():
            for f in findings:
                evidence_list.append(f"- [Subpregunta: {q}] {f}")
        evidence_context = (
            "\n".join(evidence_list) if evidence_list else "No se extrajo evidencia detallada de los documentos."
        )

        prompt = (
            "Eres el Revisor Crítico (Critical Reviewer Agent) de Argos.\n"
            "Tu tarea es auditar minuciosamente el borrador del reporte frente a la evidencia real extraída "
            "y las fuentes válidas para garantizar que NO contenga alucinaciones ni citas ficticias.\n\n"
            f"FUENTES VALIDADAS (Únicas permitidas para citar):\n{sources_context}\n\n"
            f"EVIDENCIA REAL EXTRAÍDA (Únicas afirmaciones permitidas):\n{evidence_context}\n\n"
            f"BORRADOR DEL REPORTE A AUDITAR:\n{state.final_report}\n\n"
            "REGLAS DE AUDITORÍA:\n"
            "1. Cero Alucinaciones: Cualquier hecho o dato en el borrador debe corresponder con la 'Evidencia Real Extraída'.\n"
            "2. Cero Citas Inventadas: Solo se pueden citar las fuentes listadas en 'Fuentes Validadas'. Si el redactor citó a un autor que no está en las fuentes validadas, rechaza inmediatamente.\n"
            "3. Si todo es verídico y fiel a la evidencia, aprueba (approved = True).\n"
            "4. Si detectas problemas, rechaza (approved = False) y detalla detalladamente en el 'feedback' qué afirmación o cita es incorrecta para que el redactor la elimine o corrija.\n"
        )

        llm = ChatOllama(model=config.OLLAMA_MODEL, temperature=0, base_url=config.OLLAMA_BASE_URL)
        structured_llm = llm.with_structured_output(ReviewResult)

        response = await structured_llm.ainvoke(
            [
                ("system", "Eres un revisor crítico académico enfocado en prevenir alucinaciones de IA."),
                ("user", prompt),
            ]
        )

        logger.info(f"Auditoría completada. Aprobado: {response.approved}. Feedback: {response.feedback[:100]}...")

        # Si se rechaza pero ya alcanzamos el límite de reintentos (2), aprobamos con advertencia para evitar bucles infinitos
        if not response.approved and state.review_retries >= 2:
            logger.warning("Límite de reintentos de revisión alcanzado. Aprobando reporte con anotaciones.")
            annotated_report = (
                state.final_report
                + f"\n\n---\n> ⚠️ **Nota de Revisión Crítica**: El revisor automático detectó posibles inconsistencias que no pudieron corregirse tras varios intentos:\n> {response.feedback}"
            )
            return {
                "final_report": annotated_report,
                "review_feedback": "Límite de reintentos alcanzado.",
                "review_retries": state.review_retries + 1,
            }

        return {
            "review_feedback": response.feedback if not response.approved else "Aprobado.",
            "review_retries": state.review_retries + 1,
            # Si no está aprobado, dejamos el feedback para que lo lea el escritor
        }

    except Exception as e:
        logger.error(f"Error en reviewer node: {e}")
        # Aprobamos como fallback en caso de error del LLM
        return {"review_feedback": f"Error en revisión: {e}", "review_retries": state.review_retries + 1}
