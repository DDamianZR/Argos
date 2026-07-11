import asyncio
import logging

import httpx

from config import SEARCH_TIMEOUT

logger = logging.getLogger(__name__)


async def search_semantic_scholar(query: str, limit: int = 5) -> list[dict]:
    """
    Búsqueda asíncrona en Semantic Scholar API con soporte de reintentos y
    exponential backoff ante límites de tasa (HTTP 429) o errores temporales.
    """
    logger.debug(f"Iniciando búsqueda Semantic Scholar: {query}")
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {
        "query": query,
        "limit": limit,
        "fields": "title,authors,year,abstract,venue,url,openAccessPdf,citationCount",
    }

    retries = 3
    delay = 1.5  # segundos iniciales de espera

    async with httpx.AsyncClient() as client:
        for attempt in range(retries):
            try:
                resp = await client.get(url, params=params, timeout=SEARCH_TIMEOUT)

                if resp.status_code == 429:
                    logger.warning(
                        f"Semantic Scholar retornó 429 (Límite de tasa). Reintento {attempt + 1}/{retries} en {delay}s..."
                    )
                    await asyncio.sleep(delay)
                    delay *= 2
                    continue

                resp.raise_for_status()
                data = resp.json()
                return data.get("data", [])

            except httpx.HTTPStatusError as e:
                if e.response.status_code in [500, 502, 503, 504]:
                    logger.warning(
                        f"Error de servidor {e.response.status_code} en Semantic Scholar. Reintento {attempt + 1}/{retries}..."
                    )
                    await asyncio.sleep(delay)
                    delay *= 2
                    continue
                logger.error(f"Error de estado HTTP en Semantic Scholar API: {e}")
                break
            except Exception as e:
                logger.error(f"Excepción en Semantic Scholar API: {e}")
                break

        return []
