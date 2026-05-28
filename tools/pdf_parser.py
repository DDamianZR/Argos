import logging

import pymupdf4llm

logger = logging.getLogger(__name__)


def parse_pdf(pdf_path: str) -> str:
    """
    Extrae el texto de un PDF en formato Markdown usando pymupdf4llm.
    Es 100% local y soporta documentos de dos columnas típicos de IEEE/arXiv.
    """
    logger.debug(f"Procesando PDF: {pdf_path}")
    try:
        md_text = pymupdf4llm.to_markdown(pdf_path)
        return md_text
    except Exception as e:
        logger.error(f"Error al procesar el PDF {pdf_path}: {e}")
        return ""
