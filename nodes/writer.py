import logging
from langchain_ollama import ChatOllama
from config import OLLAMA_BASE_URL, OLLAMA_MODEL
from state import AgentState
from models.schemas import ResearchReport, DebateReport
from models.prompts import WRITER_INVESTIGACION_PROMPT, WRITER_DEBATE_PROMPT

logger = logging.getLogger(__name__)

async def synthesize_report(state: AgentState) -> dict:
    """
    Sintetiza la información validada en un reporte final con estilo conversacional
    y referencias en formato APA, adaptando la estructura según el modo (investigación/debate).
    """
    logger.info("Iniciando nodo: synthesize_report")
    try:
        llm = ChatOllama(
            model=OLLAMA_MODEL,
            temperature=0,
            base_url=OLLAMA_BASE_URL
        )
        
        sources_context = "\n".join([f"- {s.authors} ({s.year}). {s.title}. {s.url}" for s in state.validated_sources])
        
        context = f"Confianza de la investigación: {state.confidence_level}\n\n"
        context += f"Fuentes validadas:\n{sources_context}\n\n"
        
        if state.mode == "debate":
            prompt = WRITER_DEBATE_PROMPT
            response_model = DebateReport
            context += f"Tesis a debatir: {state.thesis}"
        else:
            prompt = WRITER_INVESTIGACION_PROMPT
            response_model = ResearchReport
            context += f"Pregunta principal: {state.main_question}"

        logger.debug(f"Generando reporte con {len(state.validated_sources)} fuentes validadas.")
        structured_llm = llm.with_structured_output(response_model)

        response = await structured_llm.ainvoke([
            ("system", prompt),
            ("user", f"Escribe el reporte basado en este contexto:\n{context}")
        ])
        
        if state.mode == "debate":
            reporte_md = f"## La tesis en una oración\n{response.tesis}\n\n---\n\n"
            reporte_md += f"## Lo que dice la evidencia\n{response.evidencia}\n\n---\n\n"
            reporte_md += f"## Mi postura (con base en los datos)\n{response.postura}\n\n---\n\n"
            reporte_md += f"## El punto más débil de cada lado\n{response.puntos_debiles}\n\n---\n\n"
        else:
            reporte_md = f"## ¿De qué va esto?\n{response.de_que_va}\n\n---\n\n"
            reporte_md += "## Lo que encontré\n"
            for h in response.hallazgos:
                reporte_md += f"- {h.text} {h.citation}\n"
            reporte_md += "\n---\n\n"
            
            if response.comparativa:
                reporte_md += f"## Comparativa\n{response.comparativa}\n\n---\n\n"
                
            reporte_md += "## Lo que todavía no está claro\n"
            for g in response.gaps:
                reporte_md += f"- {g}\n"
            reporte_md += "\n---\n\n"
            
        reporte_md += "## Fuentes que usé\n"
        for i, f in enumerate(response.fuentes):
            reporte_md += f"{i+1}. {f.full_citation}\n"
            
        logger.info("Reporte generado exitosamente.")
        return {"final_report": reporte_md}
    except Exception as e:
        logger.error(f"Error en writer (Ollama no disponible?): {e}")
        return {"final_report": "Error: Ollama no está disponible o el modelo falló al estructurar la salida."}
