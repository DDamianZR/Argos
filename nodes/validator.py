import logging
import os
import re
import tempfile
from typing import Literal

import httpx
from langchain_ollama import ChatOllama
from lxml import html
from pydantic import BaseModel, Field

from config import ALLOWED_DOMAINS, ALLOWED_SUFFIXES, OLLAMA_BASE_URL, OLLAMA_MODEL
from models.schemas import Source
from state import AgentState
from tools.pdf_parser import parse_pdf

logger = logging.getLogger(__name__)


class ExtractedFinding(BaseModel):
    subquestion: str = Field(description="La subpregunta exacta a la que responde este hallazgo.")
    finding: str = Field(description="1-2 oraciones del hallazgo con cita corta al final en formato (Apellido, Año).")


class ExtractedFindingsList(BaseModel):
    findings: list[ExtractedFinding] = []


def is_domain_allowed(domain: str) -> bool:
    if domain in ALLOWED_DOMAINS:
        return True
    return any(domain.endswith(suffix) for suffix in ALLOWED_SUFFIXES)


async def fetch_source_content(source: Source) -> str:
    """
    Descarga el contenido de la URL del Source si está disponible.
    Soporta PDFs (de arXiv o PubMed) y páginas web HTML básicas.
    """
    url = source.url
    if not url:
        return source.abstract or ""

    # Si ya tiene un abstract y no parece ser un PDF, lo usamos por defecto para ir más rápido
    is_pdf = url.lower().endswith(".pdf") or "/pdf/" in url.lower()
    if source.abstract and not is_pdf:
        return source.abstract

    logger.info(f"Descargando contenido real de: {url}")
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }
        async with httpx.AsyncClient(follow_redirects=True) as client:
            resp = await client.get(url, headers=headers, timeout=12.0)
            if resp.status_code != 200:
                logger.warning(f"No se pudo descargar {url}: Status {resp.status_code}")
                return source.abstract or ""

            content_type = resp.headers.get("content-type", "").lower()
            if is_pdf or "application/pdf" in content_type:
                # Descargar PDF y parsearlo localmente con pymupdf4llm
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    tmp.write(resp.content)
                    tmp_path = tmp.name
                try:
                    pdf_text = parse_pdf(tmp_path)
                    logger.debug(f"PDF parseado con éxito ({len(pdf_text)} caracteres)")
                    return pdf_text
                finally:
                    try:
                        os.unlink(tmp_path)
                    except Exception:
                        pass
            else:
                # Parsear texto visible de HTML
                tree = html.fromstring(resp.content)
                for el in tree.xpath("//script | //style | //head | //nav | //footer | //header"):
                    el.getparent().remove(el)
                text = tree.text_content()
                cleaned = re.sub(r"\s+", " ", text).strip()
                # Limitar a los primeros 6000 caracteres para evitar desbordar contexto local
                return cleaned[:6000]
    except Exception as e:
        logger.warning(f"Error al descargar contenido de {url}: {e}")
    return source.abstract or ""


async def validate_sources(state: AgentState) -> dict:
    """
    Filtra las fuentes candidatas evaluando dominios y seguridad.
    Para las válidas (máximo 5), descarga su contenido real (abstract/PDF)
    y extrae hallazgos estructurados que respondan a las subpreguntas.
    """
    logger.info("Iniciando nodo: validate_sources")
    validated = list(state.validated_sources)
    retry_counts = dict(state.retry_counts)
    evidence_map = {q: list(state.evidence_map.get(q, [])) for q in state.subquestions}

    # 1. Filtrado básico de calidad y de-duplicación por título
    candidates_to_process = []
    seen_titles = {v.title.lower().strip() for v in validated}

    for source in state.candidate_sources:
        # Evitar URLs ya procesadas o duplicados de títulos muy similares
        if any(v.url == source.url for v in validated):
            continue
            
        title_key = source.title.lower().strip()
        if title_key in seen_titles:
            continue

        is_valid = True
        rejection_reason = None

        if not source.url.startswith("https://"):
            is_valid = False
            rejection_reason = "URL no segura"
        elif not is_domain_allowed(source.domain):
            is_valid = False
            rejection_reason = f"Dominio no permitido: {source.domain}"
        elif "/author/" in source.url:
            is_valid = False
            rejection_reason = "Es un perfil de autor"

        source.is_valid = is_valid
        source.rejection_reason = rejection_reason

        if is_valid:
            seen_titles.add(title_key)
            candidates_to_process.append(source)
        else:
            retry_counts[source.url] = retry_counts.get(source.url, 0) + 1

    # Limitar el procesamiento intensivo a un máximo de 5 fuentes nuevas por iteración
    # para evitar sobrecargar la máquina local y el ancho de banda.
    new_validated_sources = candidates_to_process[:5]
    
    # 2. Descargar contenido real para las nuevas fuentes validadas
    for source in new_validated_sources:
        content = await fetch_source_content(source)
        source.content = content
        validated.append(source)

    # 3. Extraer hallazgos específicos usando el LLM local para poblar el evidence_map
    if new_validated_sources and state.subquestions:
        logger.info(f"Extrayendo hallazgos de {len(new_validated_sources)} nuevas fuentes validadas...")
        try:
            llm = ChatOllama(model=OLLAMA_MODEL, temperature=0, base_url=OLLAMA_BASE_URL)
            structured_llm = llm.with_structured_output(ExtractedFindingsList)
            
            subquestions_str = "\n".join([f"- {q}" for q in state.subquestions])
            
            for source in new_validated_sources:
                doc_context = (
                    f"Título: {source.title}\n"
                    f"Autores: {source.authors}\n"
                    f"Año: {source.year}\n"
                    f"Abstract/Resumen: {source.abstract}\n"
                    f"Contenido: {source.content[:4000]}"
                )
                
                prompt = (
                    "Eres un Fact Checker y extractor de evidencia científica.\n"
                    "Tu objetivo es extraer hallazgos específicos del documento proporcionado que respondan "
                    "directamente a las siguientes subpreguntas de investigación.\n\n"
                    f"SUBPREGUNTAS:\n{subquestions_str}\n\n"
                    f"DOCUMENTO:\n{doc_context}\n\n"
                    "REGLAS:\n"
                    "1. Extrae únicamente afirmaciones fácticas respaldadas directamente por el documento. NO inventes nada.\n"
                    "2. Asocia cada hallazgo extraído con la subpregunta exacta de la lista anterior.\n"
                    "3. Cada hallazgo debe expresarse en 1-2 oraciones claras e incluir su cita corta al final, "
                    f"ej. con formato (Apellido, {source.year or 's.f.'}).\n"
                    "4. Si el documento no responde a ninguna de las subpreguntas, devuelve una lista vacía.\n"
                )
                
                response = await structured_llm.ainvoke([
                    ("system", "Eres un asistente de investigación académica que extrae evidencia real sin alucinaciones."),
                    ("user", prompt)
                ])
                
                if response and response.findings:
                    for item in response.findings:
                        sq = item.subquestion.strip()
                        # Buscar correspondencia exacta o parcial de la subpregunta
                        matched_q = None
                        for q in state.subquestions:
                            if q.lower() in sq.lower() or sq.lower() in q.lower():
                                matched_q = q
                                break
                        
                        if matched_q:
                            logger.debug(f"Hallazgo mapeado a subpregunta: '{matched_q[:40]}...' -> {item.finding}")
                            evidence_map[matched_q].append(item.finding)
                            
        except Exception as e:
            logger.error(f"Error durante la extracción de evidencias con el LLM: {e}")

    num_valid = len(validated)
    confidence = "alta"
    if num_valid < 3:
        confidence = "baja"
    elif num_valid < 5:
        confidence = "media"

    logger.info(f"Fuentes validadas totales: {num_valid}, Confianza: {confidence}")
    return {
        "validated_sources": validated,
        "retry_counts": retry_counts,
        "confidence_level": confidence,
        "evidence_map": evidence_map
    }

