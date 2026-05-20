import logging
from langchain_ollama import ChatOllama
from config import OLLAMA_BASE_URL, OLLAMA_MODEL
from state import AgentState
from models.schemas import Decomposition
from models.prompts import DECOMPOSER_PROMPT

logger = logging.getLogger(__name__)

async def decompose_question(state: AgentState) -> dict:
    """
    Descompone la pregunta principal en subpreguntas más específicas para búsqueda.
    """
    logger.info("Iniciando nodo: decompose_question")
    prompt = DECOMPOSER_PROMPT
    if state.mode == "debate":
        prompt += f"\n\nLa tesis del usuario es: {state.thesis}"
        
    try:
        llm = ChatOllama(
            model=OLLAMA_MODEL,
            temperature=0,
            base_url=OLLAMA_BASE_URL
        )
        structured_llm = llm.with_structured_output(Decomposition)
        
        response = await structured_llm.ainvoke([
            ("system", prompt),
            ("user", state.main_question)
        ])
        
        logger.info(f"Subpreguntas generadas: {len(response.subquestions)}")
        evidence_map = {q: [] for q in response.subquestions}
        
        return {
            "subquestions": response.queries_en if response.queries_en else response.subquestions,
            "evidence_map": evidence_map
        }
    except Exception as e:
        logger.error(f"Error en decomposer (Ollama no disponible?): {e}")
        # Fallback simple
        return {
            "subquestions": [state.main_question],
            "evidence_map": {state.main_question: []}
        }
