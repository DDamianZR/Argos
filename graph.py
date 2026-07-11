import logging

from langgraph.graph import END, StateGraph

from config import MAX_RETRIES
from nodes.classifier import classify_mode
from nodes.decomposer import decompose_question
from nodes.reviewer import review_report
from nodes.searcher import parallel_search
from nodes.validator import validate_sources
from nodes.writer import synthesize_report
from state import AgentState

logger = logging.getLogger(__name__)

# Definición del flujo de trabajo
workflow = StateGraph(AgentState)

# Agregar nodos al grafo
workflow.add_node("classifier", classify_mode)
workflow.add_node("decomposer", decompose_question)
workflow.add_node("searcher", parallel_search)
workflow.add_node("validator", validate_sources)
workflow.add_node("writer", synthesize_report)
workflow.add_node("reviewer", review_report)

workflow.set_entry_point("classifier")
workflow.add_edge("classifier", "decomposer")
workflow.add_edge("decomposer", "searcher")
workflow.add_edge("searcher", "validator")


def should_retry_search(state: AgentState) -> str:
    if state.search_retries >= MAX_RETRIES:
        logger.info(
            f"Límite global de reintentos de búsqueda alcanzado ({state.search_retries}/{MAX_RETRIES}). Continuando."
        )
        return "continue"

    pending = [s for s in state.candidate_sources if not s.is_valid and state.retry_counts.get(s.url, 0) < 2]
    if pending and len(state.validated_sources) < 3:
        state.search_retries += 1
        logger.info(f"Reintentando búsqueda ({state.search_retries}/{MAX_RETRIES}).")
        return "retry"
    return "continue"


def should_revise_report(state: AgentState) -> str:
    # Si hay feedback de rechazo y no hemos superado el límite de 3 revisiones, volvemos a redactar
    if state.review_feedback and state.review_feedback != "Aprobado." and state.review_retries < 3:
        logger.info(f"Reporte rechazado (Intento {state.review_retries}). Redirigiendo a re-redacción.")
        return "revise"
    logger.info("Reporte aprobado por el revisor crítico o límite de reintentos alcanzado.")
    return "approve"


workflow.add_conditional_edges("validator", should_retry_search, {"retry": "searcher", "continue": "writer"})
workflow.add_edge("writer", "reviewer")
workflow.add_conditional_edges("reviewer", should_revise_report, {"revise": "writer", "approve": END})

graph = workflow.compile()
