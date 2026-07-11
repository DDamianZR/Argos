import logging
import asyncio
import xml.etree.ElementTree as ET
import httpx

from config import SEARCH_TIMEOUT

logger = logging.getLogger(__name__)


async def search_pubmed(query: str, max_results: int = 5) -> list[dict]:
    """
    Busca artículos biomédicos en PubMed (NCBI).
    1. Usa `esearch` para obtener los PMIDs relevantes con soporte de reintentos.
    2. Usa `efetch` para recuperar y parsear el XML de los metadatos y abstracts con soporte de reintentos.
    """
    logger.debug(f"Iniciando búsqueda PubMed: {query}")
    search_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    fetch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    
    search_params = {
        "db": "pubmed",
        "term": query,
        "retmode": "json",
        "retmax": max_results,
    }
    
    retries = 3
    delay = 1.0
    
    pmids = []
    
    # 1. Obtener IDs (eSearch) con reintentos
    async with httpx.AsyncClient() as client:
        for attempt in range(retries):
            try:
                search_resp = await client.get(search_url, params=search_params, timeout=SEARCH_TIMEOUT)
                
                if search_resp.status_code == 429:
                    logger.warning(f"PubMed eSearch retornó 429. Reintento {attempt + 1}/{retries} en {delay}s...")
                    await asyncio.sleep(delay)
                    delay *= 2
                    continue
                    
                search_resp.raise_for_status()
                search_data = search_resp.json()
                pmids = search_data.get("esearchresult", {}).get("idlist", [])
                break
            except Exception as e:
                logger.error(f"Error en PubMed eSearch (intento {attempt + 1}): {e}")
                if attempt < retries - 1:
                    await asyncio.sleep(delay)
                    delay *= 2
                else:
                    return []
                    
        if not pmids:
            logger.info(f"PubMed no encontró IDs para la query: {query}")
            return []
            
        # 2. Descargar XML detallado (eFetch) con reintentos
        fetch_params = {
            "db": "pubmed",
            "id": ",".join(pmids),
            "retmode": "xml",
        }
        
        delay = 1.0  # reiniciar delay
        fetch_xml_content = None
        
        for attempt in range(retries):
            try:
                fetch_resp = await client.get(fetch_url, params=fetch_params, timeout=SEARCH_TIMEOUT * 1.5)
                
                if fetch_resp.status_code == 429:
                    logger.warning(f"PubMed eFetch retornó 429. Reintento {attempt + 1}/{retries} en {delay}s...")
                    await asyncio.sleep(delay)
                    delay *= 2
                    continue
                    
                fetch_resp.raise_for_status()
                fetch_xml_content = fetch_resp.content
                break
            except Exception as e:
                logger.error(f"Error en PubMed eFetch (intento {attempt + 1}): {e}")
                if attempt < retries - 1:
                    await asyncio.sleep(delay)
                    delay *= 2
                else:
                    return []
                    
        if not fetch_xml_content:
            return []
            
        # 3. Parsear XML
        try:
            root = ET.fromstring(fetch_xml_content)
            results = []
            
            for article in root.findall(".//PubmedArticle"):
                # PMID
                pmid_elem = article.find(".//PMID")
                pmid = pmid_elem.text.strip() if pmid_elem is not None else ""
                if not pmid:
                    continue
                    
                # Title
                title_elem = article.find(".//ArticleTitle")
                title = title_elem.text.strip().replace("\n", " ") if title_elem is not None else "Sin título"
                # Quitar corchetes de traducción
                if title.endswith(".") and title.startswith("[") and "]" in title:
                    title = title[1:title.find("]")]
                
                # Autores
                author_elems = article.findall(".//AuthorList/Author")
                authors_list = []
                for auth in author_elems:
                    last_name = auth.find("LastName")
                    fore_name = auth.find("ForeName")
                    initials = auth.find("Initials")
                    
                    if last_name is not None:
                        l_name = last_name.text.strip()
                        f_init = initials.text.strip() if initials is not None else (fore_name.text.strip()[:1] if fore_name is not None else "")
                        authors_list.append(f"{l_name}, {f_init}.")
                    else:
                        collective = auth.find("CollectiveName")
                        if collective is not None:
                            authors_list.append(collective.text.strip())
                            
                authors = ", ".join(authors_list) if authors_list else "Desconocido"
                
                # Año
                year = 0
                pub_date = article.find(".//JournalIssue/PubDate")
                if pub_date is not None:
                    year_elem = pub_date.find("Year")
                    if year_elem is not None:
                        try:
                            year = int(year_elem.text.strip()[:4])
                        except ValueError:
                            pass
                    else:
                        medline_date = pub_date.find("MedlineDate")
                        if medline_date is not None and len(medline_date.text) >= 4:
                            try:
                                year = int(medline_date.text.strip()[:4])
                                break
                            except ValueError:
                                pass
                
                # Venue
                journal_elem = article.find(".//Journal/Title")
                venue = journal_elem.text.strip() if journal_elem is not None else "PubMed"
                
                # Abstract
                abstract_texts = article.findall(".//Abstract/AbstractText")
                abstract = ""
                if abstract_texts:
                    abstract_parts = []
                    for abst_t in abstract_texts:
                        label = abst_t.get("Label")
                        text_val = abst_t.text.strip() if abst_t.text else ""
                        if text_val:
                            if label:
                                abstract_parts.append(f"{label}: {text_val}")
                            else:
                                abstract_parts.append(text_val)
                    abstract = " ".join(abstract_parts)
                
                # DOI
                doi = ""
                el_ids = article.findall(".//ArticleIdList/ArticleId")
                for el_id in el_ids:
                    if el_id.get("IdType") == "doi":
                        doi = el_id.text.strip()
                        break
                
                # URL
                url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
                if doi:
                    url = f"https://doi.org/{doi}"
                    
                results.append({
                    "title": title,
                    "authors": authors,
                    "year": year,
                    "venue": venue,
                    "url": url,
                    "abstract": abstract,
                    "pdf_url": "",
                })
                
            logger.info(f"PubMed encontró {len(results)} resultados para: {query}")
            return results
        except Exception as parse_err:
            logger.error(f"Error al parsear XML de PubMed: {parse_err}")
            return []

