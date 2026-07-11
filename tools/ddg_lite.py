import logging
import httpx
from lxml import html

logger = logging.getLogger(__name__)

async def search_duckduckgo_lite(query: str, max_results: int = 5) -> list[dict]:
    """
    Realiza una búsqueda asíncrona en DuckDuckGo Lite (libre de JS)
    usando httpx y lxml para evitar las protecciones anti-bot de la API principal.
    """
    logger.debug(f"Iniciando búsqueda en DuckDuckGo Lite: {query}")
    url = "https://lite.duckduckgo.com/lite/"
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    data = {"q": query}
    
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, data=data, headers=headers, timeout=10.0)
            if resp.status_code != 200:
                logger.error(f"Error en DuckDuckGo Lite: Status {resp.status_code}")
                return []
                
            tree = html.fromstring(resp.content)
            
            # Buscamos la tabla que contiene los enlaces de resultados
            tables = tree.xpath("//table")
            if not tables:
                logger.warning("No se encontraron tablas en el HTML de DDG Lite")
                return []
                
            # La tabla de resultados suele ser la última o tener enlaces con clase result-link
            results_table = None
            for table in tables:
                if table.xpath(".//a[@class='result-link']"):
                    results_table = table
                    break
            
            if results_table is None:
                # Si no encontramos con la clase result-link, usamos el árbol completo
                results_table = tree
                
            links = results_table.xpath(".//a[@class='result-link']")
            results = []
            
            for a in links[:max_results]:
                title = a.text_content().strip()
                href = a.get("href", "")
                
                # El snippet está en la siguiente fila (tr) que contiene td[@class='result-snippet']
                snippet = ""
                tr = a.getparent()
                if tr is not None:
                    # En HTML, a está dentro de un td, y el td está dentro de un tr
                    # Si 'a' está en td, su padre es td, y su abuelo es tr
                    tr_parent = tr.getparent()
                    if tr_parent is not None and tr_parent.tag == "tr":
                        tr = tr_parent
                        
                    next_trs = tr.xpath("./following-sibling::tr")
                    for next_tr in next_trs:
                        snippet_tds = next_tr.xpath(".//td[@class='result-snippet']")
                        if snippet_tds:
                            snippet = snippet_tds[0].text_content().strip()
                            break
                        # Si encontramos otra fila con link, paramos
                        if next_tr.xpath(".//a[@class='result-link']"):
                            break
                
                results.append({
                    "title": title,
                    "url": href,
                    "description": snippet
                })
                
            logger.info(f"DDG Lite encontró {len(results)} resultados para la query: {query}")
            return results
            
    except Exception as e:
        logger.error(f"Excepción durante la búsqueda en DuckDuckGo Lite: {e}")
        return []
