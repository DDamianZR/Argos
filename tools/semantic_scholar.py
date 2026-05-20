import httpx
import logging
from typing import List, Dict
from config import SEARCH_TIMEOUT

logger = logging.getLogger(__name__)

async def search_semantic_scholar(query: str, limit: int = 5) -> List[Dict]:
    """
    Búsqueda asíncrona en Semantic Scholar API.
    """
    logger.debug(f"Iniciando búsqueda Semantic Scholar: {query}")
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {
        "query": query,
        "limit": limit,
        "fields": "title,authors,year,abstract,venue,url,openAccessPdf,citationCount"
    }
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(url, params=params, timeout=SEARCH_TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
            return data.get("data", [])
        except Exception as e:
            logger.error(f"Error en Semantic Scholar API: {e}")
            return []
