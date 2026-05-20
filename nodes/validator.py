import logging
from state import AgentState
from config import ALLOWED_DOMAINS, ALLOWED_SUFFIXES

logger = logging.getLogger(__name__)

def is_domain_allowed(domain: str) -> bool:
    if domain in ALLOWED_DOMAINS:
        return True
    for suffix in ALLOWED_SUFFIXES:
        if domain.endswith(suffix):
            return True
    return False

def validate_sources(state: AgentState) -> dict:
    """
    Filtra las fuentes candidatas, verificando que provengan de dominios permitidos,
    tengan URL segura y no sean simplemente perfiles de autores.
    """
    logger.info("Iniciando nodo: validate_sources")
    validated = list(state.validated_sources)
    retry_counts = dict(state.retry_counts)
    
    for source in state.candidate_sources:
        if any(v.url == source.url for v in validated):
            continue
            
        is_valid = True
        rejection_reason = None
        
        if not source.url.startswith("https://"):
            is_valid = False
            rejection_reason = "URL no segura"
        elif not is_domain_allowed(source.domain):
            is_valid = False
            rejection_reason = f"Dominio no permitido: {source.domain}"
        elif "/author/" in source.url:
            is_valid = False
            rejection_reason = "Es un perfil de autor"
            
        source.is_valid = is_valid
        source.rejection_reason = rejection_reason
        
        if is_valid:
            if not any(v.url == source.url for v in validated):
                validated.append(source)
        else:
            retry_counts[source.url] = retry_counts.get(source.url, 0) + 1
            
    num_valid = len(validated)
    confidence = "alta"
    if num_valid < 3:
        confidence = "baja"
    elif num_valid < 5:
        confidence = "media"
        
    logger.info(f"Fuentes validadas: {num_valid}, Confianza: {confidence}")
    return {
        "validated_sources": validated,
        "retry_counts": retry_counts,
        "confidence_level": confidence
    }
