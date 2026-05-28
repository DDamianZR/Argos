import asyncio
import logging

from config import EXA_API_KEY, MAX_SEARCH_RESULTS, TAVILY_API_KEY
from models.schemas import Source
from state import AgentState
from tools.ddg_search import search_duckduckgo
from tools.exa_search import search_exa
from tools.semantic_scholar import search_semantic_scholar
from tools.tavily_search import search_tavily

logger = logging.getLogger(__name__)


async def parallel_search(state: AgentState) -> dict:
    """
    Realiza búsquedas en paralelo para cada subpregunta utilizando múltiples fuentes.
    Prioriza bases académicas abiertas y usa fuentes opcionales si están configuradas.
    """
    logger.info("Iniciando nodo: parallel_search")
    all_candidate_sources = list(state.candidate_sources)
    queries = state.subquestions

    async def search_for_query(query: str):
        logger.debug(f"Buscando query: {query}")

        # Construir tareas con nombres para evitar bugs de indexación posicional
        named_tasks: dict[str, object] = {
            "semantic_scholar": search_semantic_scholar(query, limit=MAX_SEARCH_RESULTS),
            "duckduckgo": search_duckduckgo(query, max_results=MAX_SEARCH_RESULTS),
        }

        if EXA_API_KEY and EXA_API_KEY != "your_exa_api_key_here":
            named_tasks["exa"] = search_exa(query, num_results=MAX_SEARCH_RESULTS)

        if TAVILY_API_KEY and TAVILY_API_KEY != "your_tavily_api_key_here":
            named_tasks["tavily"] = search_tavily(query, max_results=MAX_SEARCH_RESULTS)

        keys = list(named_tasks.keys())
        gathered = await asyncio.gather(*named_tasks.values(), return_exceptions=True)
        results_map = dict(zip(keys, gathered, strict=True))

        ss_res = results_map.get("semantic_scholar", [])
        ddg_res = results_map.get("duckduckgo", [])
        exa_res = results_map.get("exa", [])
        tavily_res = results_map.get("tavily", [])

        sources = []

        if not isinstance(ss_res, Exception) and ss_res:
            for r in ss_res:
                sources.append(
                    Source(
                        authors=r.get("authors", [{"name": "Desconocido"}])[0].get("name", "Desconocido")
                        if r.get("authors")
                        else "Desconocido",
                        year=r.get("year") or 0,
                        title=r.get("title", ""),
                        venue=r.get("venue", ""),
                        url=r.get("url", ""),
                        domain="semanticscholar.org",
                    )
                )
        elif isinstance(ss_res, Exception):
            logger.error(f"Error en Semantic Scholar: {ss_res}")

        if not isinstance(ddg_res, Exception) and ddg_res:
            for r in ddg_res:
                url = r.get("href", r.get("url", ""))
                sources.append(
                    Source(
                        authors="Desconocido",
                        year=0,
                        title=r.get("title", ""),
                        venue="",
                        url=url,
                        domain=url.split("/")[2] if "//" in url else url,
                    )
                )
        elif isinstance(ddg_res, Exception):
            logger.error(f"Error en DDG: {ddg_res}")

        if not isinstance(exa_res, Exception) and exa_res:
            for r in exa_res:
                url = r.get("url", "")
                sources.append(
                    Source(
                        authors=r.get("author", "Desconocido") or "Desconocido",
                        year=0,
                        title=r.get("title", ""),
                        venue="",
                        url=url,
                        domain=url.split("/")[2] if "//" in url else url,
                    )
                )

        if not isinstance(tavily_res, Exception) and tavily_res:
            for r in tavily_res:
                url = r.get("url", "")
                sources.append(
                    Source(
                        authors="Desconocido",
                        year=0,
                        title=r.get("title", ""),
                        venue="",
                        url=url,
                        domain=url.split("/")[2] if "//" in url else url,
                    )
                )

        return sources

    results = await asyncio.gather(*(search_for_query(q) for q in queries))

    for r in results:
        all_candidate_sources.extend(r)

    logger.info(f"Se encontraron {len(all_candidate_sources)} fuentes candidatas en total")
    return {"candidate_sources": all_candidate_sources}
