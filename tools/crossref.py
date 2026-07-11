import logging
import re
import httpx

from config import SEARCH_TIMEOUT

logger = logging.getLogger(__name__)

def clean_abstract_xml(text: str) -> str:
    """
    Limpia etiquetas XML/JATS del abstract devuelto por CrossRef
    (ej. <jats:p>, <jats:title>, etc.).
    """
    if not text:
        return ""
    # Quitar cualquier etiqueta <...>
    cleaned = re.sub(r"<[^>]+>", "", text)
    # Limpiar espacios repetidos
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip()

async def search_crossref(query: str, max_results: int = 5) -> list[dict]:
    """
    Realiza una búsqueda asíncrona en la API pública de CrossRef.
    Retorna metadatos de publicaciones científicas y DOIs.
    """
    logger.debug(f"Iniciando búsqueda CrossRef: {query}")
    url = "https://api.crossref.org/works"
    params = {
        "query": query,
        "rows": max_results,
        # Identificarse en el pool de cortesía de CrossRef
        "mailto": "argos-agent@example.com",
    }
    
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, params=params, timeout=SEARCH_TIMEOUT)
            if resp.status_code != 200:
                logger.error(f"Error en CrossRef API: Status {resp.status_code}")
                return []
                
            data = resp.json()
            items = data.get("message", {}).get("items", [])
            
            results = []
            for item in items:
                # Title
                titles = item.get("title", [])
                title = titles[0].strip().replace("\n", " ") if titles else "Sin título"
                
                # Autores
                author_list = item.get("author", [])
                authors_parts = []
                for auth in author_list:
                    family = auth.get("family", "").strip()
                    given = auth.get("given", "").strip()
                    if family:
                        if given:
                            authors_parts.append(f"{family}, {given[:1]}.")
                        else:
                            authors_parts.append(family)
                authors = ", ".join(authors_parts) if authors_parts else "Desconocido"
                
                # Año
                year = 0
                issued = item.get("issued", {})
                date_parts = issued.get("date-parts", [])
                if date_parts and date_parts[0]:
                    try:
                        year = int(date_parts[0][0])
                    except ValueError:
                        pass
                if year == 0:
                    # Alternativas
                    for key in ["published-print", "published-online", "created"]:
                        parts = item.get(key, {}).get("date-parts", [])
                        if parts and parts[0]:
                            try:
                                year = int(parts[0][0])
                                break
                            except ValueError:
                                pass
                
                # Revista/Venue
                containers = item.get("container-title", [])
                venue = containers[0].strip() if containers else (item.get("publisher", "").strip() or "CrossRef")
                
                # URL
                url_val = item.get("URL", "") or item.get("doi-url", "") or f"https://doi.org/{item.get('DOI', '')}"
                
                # Abstract
                abstract_xml = item.get("abstract", "")
                abstract = clean_abstract_xml(abstract_xml)
                
                results.append({
                    "title": title,
                    "authors": authors,
                    "year": year,
                    "venue": venue,
                    "url": url_val,
                    "abstract": abstract,
                    "pdf_url": "",
                })
                
            logger.info(f"CrossRef encontró {len(results)} resultados para: {query}")
            return results
            
    except Exception as e:
        logger.error(f"Excepción al buscar en CrossRef API: {e}")
        return []
