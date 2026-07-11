import contextlib
import logging
import re
import xml.etree.ElementTree as ET

import httpx

from config import SEARCH_TIMEOUT

logger = logging.getLogger(__name__)


def format_arxiv_query(query: str) -> str:
    """
    Limpia la consulta quitando stop-words y palabras vacías,
    y construye una consulta utilizando operadores AND para maximizar relevancia.
    """
    # Quitar puntuación y pasar a minúsculas
    clean_query = re.sub(r"[^\w\s]", " ", query.lower())
    words = clean_query.split()

    stop_words = {
        "what",
        "are",
        "the",
        "how",
        "that",
        "in",
        "of",
        "is",
        "there",
        "to",
        "when",
        "discussing",
        "a",
        "an",
        "and",
        "or",
        "for",
        "with",
        "on",
        "about",
        "by",
        "which",
        "do",
        "does",
        "did",
        "effect",
        "effects",
        "impact",
        "relationship",
        "between",
        "supporting",
        "empirical",
        "evidence",
        "referred",
        "discussed",
        "study",
        "studies",
        "research",
        "de",
        "la",
        "en",
        "el",
        "los",
        "las",
    }

    keywords = [w for w in words if w not in stop_words and len(w) > 2]

    if not keywords:
        # Fallback si se queda vacío
        return f"all:{query.replace(' ', '+')}"

    # Limitar a máximo 4 palabras clave para evitar consultas hiper-restrictivas que devuelvan 0 resultados
    keywords = keywords[:4]

    return "+AND+".join([f"all:{w}" for w in keywords])


async def search_arxiv(query: str, max_results: int = 5) -> list[dict]:
    """
    Realiza una búsqueda asíncrona en la API de arXiv.
    Retorna metadatos estructurados junto con el abstract y el link del PDF.
    """
    logger.debug(f"Iniciando búsqueda arXiv: {query}")
    formatted_query = format_arxiv_query(query)
    url = f"https://export.arxiv.org/api/query?search_query={formatted_query}&max_results={max_results}"

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, timeout=SEARCH_TIMEOUT)
            if resp.status_code != 200:
                logger.error(f"Error en arXiv API: Status {resp.status_code}")
                return []

            # Parsear XML Atom Feed
            root = ET.fromstring(resp.content)

            # Namespaces de Atom
            ns = {"atom": "http://www.w3.org/2005/Atom"}
            entries = root.findall("atom:entry", ns)

            results = []
            for entry in entries:
                title_elem = entry.find("atom:title", ns)
                title = title_elem.text.strip().replace("\n", " ") if title_elem is not None else ""

                # Autores
                author_elems = entry.findall("atom:author", ns)
                authors_list = []
                for auth in author_elems:
                    name_elem = auth.find("atom:name", ns)
                    if name_elem is not None:
                        authors_list.append(name_elem.text.strip())
                authors = ", ".join(authors_list) if authors_list else "Desconocido"

                # Año de publicación
                pub_elem = entry.find("atom:published", ns)
                year = 0
                if pub_elem is not None and len(pub_elem.text) >= 4:
                    with contextlib.suppress(ValueError):
                        year = int(pub_elem.text[:4])

                # Resumen (Abstract)
                summary_elem = entry.find("atom:summary", ns)
                abstract = summary_elem.text.strip().replace("\n", " ") if summary_elem is not None else ""

                # URLs
                url_val = ""
                pdf_url = ""
                links = entry.findall("atom:link", ns)
                for link in links:
                    rel = link.get("rel")
                    href = link.get("href", "")
                    title_attr = link.get("title")

                    if rel == "alternate":
                        url_val = href
                    elif rel == "related" and title_attr == "pdf" or title_attr == "pdf":
                        pdf_url = href

                # Fallbacks para URLs
                if not url_val and pdf_url:
                    url_val = pdf_url.replace("/pdf/", "/abs/")
                if not pdf_url and url_val:
                    pdf_url = url_val.replace("/abs/", "/pdf/")
                if pdf_url and not pdf_url.endswith(".pdf"):
                    pdf_url += ".pdf"

                results.append(
                    {
                        "title": title,
                        "authors": authors,
                        "year": year,
                        "venue": "arXiv",
                        "url": url_val or pdf_url,
                        "abstract": abstract,
                        "pdf_url": pdf_url,
                    }
                )

            logger.info(f"arXiv encontró {len(results)} resultados para: {query}")
            return results

    except Exception as e:
        logger.error(f"Excepción al buscar en arXiv API: {e}")
        return []
