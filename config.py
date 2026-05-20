import os
import logging
from dotenv import load_dotenv

load_dotenv()

# Configuración de Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# Configuración del LLM local
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

# Configuración de Búsqueda
MAX_SEARCH_RESULTS = int(os.getenv("MAX_SEARCH_RESULTS", "5"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "2"))
SEARCH_TIMEOUT = float(os.getenv("SEARCH_TIMEOUT", "15.0"))

# APIs opcionales
EXA_API_KEY = os.getenv("EXA_API_KEY", "")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")

ALLOWED_DOMAINS = [
    "semanticscholar.org",
    "pubmed.ncbi.nlm.nih.gov",
    "arxiv.org",
    "ieeexplore.ieee.org",
    "jstor.org",
    "scholar.google.com",
    "books.google.com",
    "who.int",          # OMS
    "nasa.gov",
    "conacyt.mx",
    "sep.gob.mx",
]

ALLOWED_SUFFIXES = [".edu", ".ac.uk", ".unam.mx", ".gob.mx"]
