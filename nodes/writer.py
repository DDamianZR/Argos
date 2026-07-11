import logging

from langchain_ollama import ChatOllama

from config import OLLAMA_BASE_URL, OLLAMA_MODEL
from models.prompts import WRITER_DEBATE_PROMPT, WRITER_INVESTIGACION_PROMPT
from models.schemas import DebateReport, ResearchReport
from state import AgentState

logger = logging.getLogger(__name__)


async def synthesize_report(state: AgentState) -> dict:
    """
    Sintetiza la información validada en un reporte final con estilo conversacional
    y referencias en formato APA, adaptando la estructura según el modo (investigación/debate).
    Usa la evidencia real extraída en el evidence_map y atiende al feedback de revisión crítica.
    """
    logger.info("Iniciando nodo: synthesize_report")
    try:
        llm = ChatOllama(model=OLLAMA_MODEL, temperature=0, base_url=OLLAMA_BASE_URL)

        sources_context = "\n".join([f"- {s.authors} ({s.year}). {s.title}. {s.url}" for s in state.validated_sources])
        
        # Construir el contexto de la evidencia empírica real
        evidence_list = []
        for q, findings in state.evidence_map.items():
            if findings:
                evidence_list.append(f"Subpregunta / Línea de investigación: {q}")
                for f in findings:
                    evidence_list.append(f"  - {f}")
        
        evidence_context = "\n".join(evidence_list) if evidence_list else "No se dispone de evidencia empírica directa de los abstracts/documentos."

        context = f"Confianza de la investigación: {state.confidence_level}\n\n"
        context += f"Fuentes validadas (Citas permitidas):\n{sources_context}\n\n"
        context += f"Evidencia empírica extraída de las fuentes:\n{evidence_context}\n\n"
        
        # Integrar feedback de la revisión crítica si existe
        if state.review_feedback and state.review_feedback != "Aprobado.":
            logger.info("Aplicando feedback de la revisión crítica anterior al redactor.")
            context += (
                f"\n⚠️ CRITICAL FEEDBACK DE REVISIÓN ANTERIOR (DEBES CORREGIR ESTO):\n"
                f"{state.review_feedback}\n\n"
            )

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

        response = await structured_llm.ainvoke(
            [("system", prompt), ("user", f"Escribe el reporte basado en este contexto:\n{context}")]
        )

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
            reporte_md += f"{i + 1}. {f.full_citation}\n"

        logger.info("Reporte generado exitosamente.")
        return {"final_report": reporte_md}
    except Exception as e:
        logger.error(f"Error en writer (Ollama no disponible?): {e}")
        return {"final_report": f"Error: El modelo local no pudo redactar el reporte. Detalles: {e}"}

