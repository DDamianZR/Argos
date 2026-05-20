import logging
from exa_py import Exa
from config import EXA_API_KEY
import asyncio

logger = logging.getLogger(__name__)

def _search_exa_sync(query: str, num_results: int = 5) -> list[dict]:
    """
    Realiza una búsqueda síncrona en Exa.
    """
    if not EXA_API_KEY or EXA_API_KEY == "your_exa_api_key_here":
        logger.warning("EXA_API_KEY no configurada.")
        return []
        
    exa = Exa(api_key=EXA_API_KEY)
    
    try:
        results = exa.search_and_contents(
            query,
            type="neural",
            include_domains=["arxiv.org", "pubmed.ncbi.nlm.nih.gov", ".edu", ".ac.uk", ".unam.mx"],
            num_results=num_results
        )
        
        parsed_results = []
        if results and hasattr(results, 'results'):
            for r in results.results:
                parsed_results.append({
                    "title": r.title,
                    "url": r.url,
                    "author": getattr(r, 'author', ''),
                    "text": getattr(r, 'text', '')
                })
        return parsed_results
    except Exception as e:
        logger.error(f"Error en Exa Search: {e}")
        return []

async def search_exa(query: str, num_results: int = 5) -> list[dict]:
    """
    Búsqueda asíncrona en Exa usando to_thread.
    """
    logger.debug(f"Iniciando búsqueda Exa: {query}")
    return await asyncio.to_thread(_search_exa_sync, query, num_results)
