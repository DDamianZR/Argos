import asyncio
import logging

from duckduckgo_search import DDGS

logger = logging.getLogger(__name__)


async def search_duckduckgo(query: str, max_results: int = 5) -> list[dict]:
    """
    Realiza una búsqueda asíncrona en DuckDuckGo usando run_in_executor.
    """
    logger.debug(f"Iniciando búsqueda DDG: {query}")

    def _sync_search():
        try:
            site_filters = " OR ".join(
                [f"site:{domain}" for domain in ["edu", "arxiv.org", "pubmed.ncbi.nlm.nih.gov", "semanticscholar.org"]]
            )
            search_query = f"{query} {site_filters}"

            with DDGS() as ddgs:
                return list(ddgs.text(search_query, max_results=max_results))
        except Exception as e:
            logger.error(f"Error en DuckDuckGo Search: {e}")
            return []

    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, _sync_search)
