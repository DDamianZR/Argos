import logging
from tavily import AsyncTavilyClient
from config import TAVILY_API_KEY, ALLOWED_DOMAINS

logger = logging.getLogger(__name__)

async def search_tavily(query: str, max_results: int = 5) -> list[dict]:
    """
    Realiza una búsqueda asíncrona en Tavily.
    """
    if not TAVILY_API_KEY or TAVILY_API_KEY == "your_tavily_api_key_here":
        logger.warning("TAVILY_API_KEY no configurada.")
        return []
    
    logger.debug(f"Iniciando búsqueda Tavily: {query}")
    client = AsyncTavilyClient(api_key=TAVILY_API_KEY)
    
    try:
        response = await client.search(
            query=query,
            search_depth="advanced",
            include_raw_content=True,
            include_domains=ALLOWED_DOMAINS,
            max_results=max_results
        )
        return response.get("results", [])
    except Exception as e:
        logger.error(f"Error en Tavily Search: {e}")
        return []
