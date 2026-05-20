import logging
from pydantic import BaseModel
from typing import Literal
from langchain_ollama import ChatOllama
from config import OLLAMA_BASE_URL, OLLAMA_MODEL
from state import AgentState
from models.prompts import CLASSIFIER_PROMPT

logger = logging.getLogger(__name__)

class ClassificationResult(BaseModel):
    mode: Literal["investigacion", "debate"]
    main_question: str
    thesis: str = ""

async def classify_mode(state: AgentState) -> dict:
    """
    Clasifica la intención del usuario y extrae la pregunta principal o tesis.
    """
    logger.info("Iniciando nodo: classify_mode")
    try:
        llm = ChatOllama(
            model=OLLAMA_MODEL,
            temperature=0,
            base_url=OLLAMA_BASE_URL
        )
        structured_llm = llm.with_structured_output(ClassificationResult)
        
        response = await structured_llm.ainvoke([
            ("system", CLASSIFIER_PROMPT),
            ("user", state.user_message)
        ])
        
        logger.info(f"Modo detectado: {response.mode}")
        return {
            "mode": response.mode,
            "main_question": response.main_question,
            "thesis": response.thesis if response.mode == "debate" else ""
        }
    except Exception as e:
        logger.error(f"Error en classifier (Ollama no disponible?): {e}")
        # Fallback simple
        msg = state.user_message.lower()
        if any(w in msg for w in ["opinas", "creo", "defiende", "refuta", "argumenta"]):
            return {"mode": "debate", "main_question": state.user_message, "thesis": state.user_message}
        return {"mode": "investigacion", "main_question": state.user_message}
