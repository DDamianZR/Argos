import asyncio
import logging

from config import EXA_API_KEY, MAX_SEARCH_RESULTS, TAVILY_API_KEY
from models.schemas import Source
from state import AgentState
from tools.ddg_lite import search_duckduckgo_lite
from tools.exa_search import search_exa
from tools.semantic_scholar import search_semantic_scholar
from tools.tavily_search import search_tavily
from tools.arxiv import search_arxiv
from tools.pubmed import search_pubmed
from tools.crossref import search_crossref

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
            "arxiv": search_arxiv(query, max_results=MAX_SEARCH_RESULTS),
            "pubmed": search_pubmed(query, max_results=MAX_SEARCH_RESULTS),
            "crossref": search_crossref(query, max_results=MAX_SEARCH_RESULTS),
            "duckduckgo_lite": search_duckduckgo_lite(query, max_results=MAX_SEARCH_RESULTS),
        }

        if EXA_API_KEY and EXA_API_KEY != "your_exa_api_key_here":
            named_tasks["exa"] = search_exa(query, num_results=MAX_SEARCH_RESULTS)

        if TAVILY_API_KEY and TAVILY_API_KEY != "your_tavily_api_key_here":
            named_tasks["tavily"] = search_tavily(query, max_results=MAX_SEARCH_RESULTS)

        keys = list(named_tasks.keys())
        gathered = await asyncio.gather(*named_tasks.values(), return_exceptions=True)
        results_map = dict(zip(keys, gathered, strict=True))

        ss_res = results_map.get("semantic_scholar", [])
        arxiv_res = results_map.get("arxiv", [])
        pubmed_res = results_map.get("pubmed", [])
        cr_res = results_map.get("crossref", [])
        ddg_res = results_map.get("duckduckgo_lite", [])
        exa_res = results_map.get("exa", [])
        tavily_res = results_map.get("tavily", [])

        sources = []

        # 1. Semantic Scholar
        if not isinstance(ss_res, Exception) and ss_res:
            for r in ss_res:
                authors_list = [a.get("name", "Desconocido") for a in r.get("authors", [])] if r.get("authors") else []
                authors = ", ".join(authors_list) if authors_list else "Desconocido"
                sources.append(
                    Source(
                        authors=authors,
                        year=r.get("year") or 0,
                        title=r.get("title", ""),
                        venue=r.get("venue", "") or "Semantic Scholar",
                        url=r.get("url") or r.get("openAccessPdf", {}).get("url", ""),
                        domain="semanticscholar.org",
                        abstract=r.get("abstract") or "",
                    )
                )
        elif isinstance(ss_res, Exception):
            logger.error(f"Error en Semantic Scholar: {ss_res}")

        # 2. arXiv
        if not isinstance(arxiv_res, Exception) and arxiv_res:
            for r in arxiv_res:
                sources.append(
                    Source(
                        authors=r.get("authors", "Desconocido"),
                        year=r.get("year") or 0,
                        title=r.get("title", ""),
                        venue="arXiv",
                        url=r.get("url", ""),
                        domain="arxiv.org",
                        abstract=r.get("abstract", ""),
                    )
                )
        elif isinstance(arxiv_res, Exception):
            logger.error(f"Error en arXiv: {arxiv_res}")

        # 3. PubMed
        if not isinstance(pubmed_res, Exception) and pubmed_res:
            for r in pubmed_res:
                sources.append(
                    Source(
                        authors=r.get("authors", "Desconocido"),
                        year=r.get("year") or 0,
                        title=r.get("title", ""),
                        venue=r.get("venue", "PubMed"),
                        url=r.get("url", ""),
                        domain="pubmed.ncbi.nlm.nih.gov",
                        abstract=r.get("abstract", ""),
                    )
                )
        elif isinstance(pubmed_res, Exception):
            logger.error(f"Error en PubMed: {pubmed_res}")

        # 4. CrossRef
        if not isinstance(cr_res, Exception) and cr_res:
            for r in cr_res:
                url = r.get("url", "")
                sources.append(
                    Source(
                        authors=r.get("authors", "Desconocido"),
                        year=r.get("year") or 0,
                        title=r.get("title", ""),
                        venue=r.get("venue", "CrossRef"),
                        url=url,
                        domain=url.split("/")[2] if "//" in url else "crossref.org",
                        abstract=r.get("abstract", ""),
                    )
                )
        elif isinstance(cr_res, Exception):
            logger.error(f"Error en CrossRef: {cr_res}")

        # 5. DuckDuckGo Lite
        if not isinstance(ddg_res, Exception) and ddg_res:
            for r in ddg_res:
                url = r.get("url", "")
                sources.append(
                    Source(
                        authors="Desconocido",
                        year=0,
                        title=r.get("title", ""),
                        venue="Web Search",
                        url=url,
                        domain=url.split("/")[2] if "//" in url else url,
                        abstract=r.get("description", ""),
                    )
                )
        elif isinstance(ddg_res, Exception):
            logger.error(f"Error en DDG Lite: {ddg_res}")

        # 6. Exa
        if not isinstance(exa_res, Exception) and exa_res:
            for r in exa_res:
                url = r.get("url", "")
                sources.append(
                    Source(
                        authors=r.get("author", "Desconocido") or "Desconocido",
                        year=0,
                        title=r.get("title", ""),
                        venue="Exa Search",
                        url=url,
                        domain=url.split("/")[2] if "//" in url else url,
                        abstract=r.get("text", ""),
                    )
                )

        # 7. Tavily
        if not isinstance(tavily_res, Exception) and tavily_res:
            for r in tavily_res:
                url = r.get("url", "")
                sources.append(
                    Source(
                        authors="Desconocido",
                        year=0,
                        title=r.get("title", ""),
                        venue="Tavily Search",
                        url=url,
                        domain=url.split("/")[2] if "//" in url else url,
                        abstract=r.get("content", ""),
                    )
                )

        return sources

    results = await asyncio.gather(*(search_for_query(q) for q in queries))

    for r in results:
        all_candidate_sources.extend(r)

    # Eliminar duplicados exactos por URL para reducir sobrecarga
    seen_urls = set()
    unique_candidates = []
    for s in all_candidate_sources:
        if s.url not in seen_urls:
            seen_urls.add(s.url)
            unique_candidates.append(s)

    logger.info(f"Se encontraron {len(unique_candidates)} fuentes candidatas únicas")
    return {"candidate_sources": unique_candidates}

