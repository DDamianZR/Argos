import argparse
import asyncio
import datetime
import json
import logging
import os
import re
import sys

import httpx

import config
from _version import __version__
from graph import graph
from state import AgentState

logger = logging.getLogger(__name__)

HISTORY_FILE = "research_history.json"


def _configure_logging(verbose: bool) -> None:
    """CLI: por defecto queremos consola limpia (WARNING); con --verbose subimos a INFO."""
    level = logging.INFO if verbose else logging.WARNING
    logging.getLogger().setLevel(level)


def save_to_history(query: str, report: str, sources: list) -> None:
    """Guarda la consulta, el reporte y las fuentes validadas en un archivo JSON local."""
    history_data = []
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, encoding="utf-8") as f:
                history_data = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            logger.warning(f"No se pudo leer el historial existente ({e}). Se creará uno nuevo.")

    history_entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "query": query,
        "report": report,
        "sources": [
            {
                "title": s.title,
                "authors": s.authors,
                "year": s.year,
                "url": s.url,
                "venue": s.venue,
            }
            for s in sources
        ],
    }
    history_data.append(history_entry)

    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history_data, f, ensure_ascii=False, indent=2)
        logger.info(f"Historial de investigación guardado en {HISTORY_FILE}")
    except OSError as e:
        logger.error(f"No se pudo escribir el historial en {HISTORY_FILE}: {e}")


def _slugify(text: str, max_len: int = 60) -> str:
    """Convierte una consulta en un nombre de archivo seguro."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    return text[:max_len].strip("-") or "reporte"


def save_report_to_file(path: str, query: str, report: str) -> None:
    """Escribe el reporte en Markdown con un encabezado con la consulta y la fecha."""
    header = (
        f"<!-- Generado por Argos v{__version__} el "
        f"{datetime.datetime.now().isoformat(timespec='seconds')} -->\n"
        f"# Consulta\n> {query}\n\n---\n\n"
    )
    with open(path, "w", encoding="utf-8") as f:
        f.write(header + report)
    print(f"📄 Reporte guardado en {path}")


async def _fetch_ollama_tags(base_url: str) -> list[str] | None:
    """Devuelve la lista de modelos instalados en Ollama, o None si no se puede consultar."""
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{base_url}/api/tags", timeout=3.0)
            if resp.status_code != 200:
                return None
            data = resp.json()
            return [m.get("name", "") for m in data.get("models", [])]
    except (httpx.HTTPError, ValueError):
        return None


async def check_ollama(model: str) -> None:
    """Verifica que Ollama esté corriendo y que el modelo solicitado esté instalado."""
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(config.OLLAMA_BASE_URL, timeout=2.0)
            if resp.status_code != 200:
                print(f"⚠️  Advertencia: Ollama respondió con status {resp.status_code}")
    except httpx.HTTPError:
        print(f"❌ No se puede conectar a Ollama en {config.OLLAMA_BASE_URL}")
        print("   Asegúrate de que Ollama esté corriendo (`ollama serve` o abre la app).")
        sys.exit(1)

    tags = await _fetch_ollama_tags(config.OLLAMA_BASE_URL)
    if tags is not None:
        installed = {t.split(":")[0] for t in tags} | set(tags)
        if model not in installed and model.split(":")[0] not in installed:
            print(f"❌ El modelo '{model}' no está instalado en Ollama.")
            print(f"   Descárgalo con:  ollama pull {model}")
            if tags:
                print(f"   Instalados actualmente: {', '.join(sorted(tags))}")
            sys.exit(1)


async def run_argos(user_message: str) -> tuple[str, list]:
    initial_state = AgentState(user_message=user_message)
    print("Iniciando análisis... (esto puede tomar un momento)")

    try:
        result = await graph.ainvoke(initial_state)
        report = result.get("final_report", "")
        sources = result.get("validated_sources", [])
        save_to_history(user_message, report, sources)
        return report, sources
    except Exception as e:
        logger.error(f"Error durante la ejecución del grafo: {e}")
        return f"Ocurrió un error: {e}", []


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="argos",
        description="Argos — Agente Investigador Académico (100% local, vía Ollama).",
        epilog=(
            "Ejemplos:\n"
            "  argos                                     # modo interactivo\n"
            '  argos -q "efectos del ayuno intermitente"  # una sola consulta\n'
            '  argos -q "..." -o reporte.md              # guardar en Markdown\n'
            '  argos -q "..." -m mistral                  # elegir modelo Ollama\n'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"Argos {__version__}")
    parser.add_argument("--query", "-q", type=str, help="Ejecuta una consulta directamente y sale")
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        help="Guarda el reporte como archivo Markdown en la ruta indicada",
    )
    parser.add_argument(
        "--model",
        "-m",
        type=str,
        help=f"Modelo de Ollama a usar (por defecto: {config.OLLAMA_MODEL})",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Muestra logs INFO en la consola (por defecto sólo WARNING)",
    )
    return parser


async def main() -> None:
    if sys.platform.startswith("win"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass

    args = _build_parser().parse_args()
    _configure_logging(args.verbose)

    if args.model:
        config.OLLAMA_MODEL = args.model
        os.environ["OLLAMA_MODEL"] = args.model

    await check_ollama(config.OLLAMA_MODEL)

    if args.query:
        report, _ = await run_argos(args.query)
        print("\n" + "=" * 50 + "\n")
        print(report)
        print("\n" + "=" * 50)
        if args.output:
            save_report_to_file(args.output, args.query, report)
        return

    print(f"🏛️  Argos v{__version__} — Agente Investigador Académico")
    print(f"    Modelo: {config.OLLAMA_MODEL}")
    print("    Prueba con:")
    print("      • ¿Qué evidencia hay sobre el ayuno intermitente y la microbiota?")
    print("      • Creo que la IA reemplazará a los programadores en 5 años. (modo debate)")
    print("    Escribe 'salir' para terminar.\n")

    while True:
        try:
            query = input("🏛️  Argos > ")
            if query.lower() in {"salir", "exit", "quit"}:
                break
            if not query.strip():
                continue

            report, _ = await run_argos(query)
            print("\n" + "=" * 50 + "\n")
            print(report)
            print("\n" + "=" * 50)

            if args.output:
                save_report_to_file(args.output, query, report)

        except (KeyboardInterrupt, EOFError):
            print()  # newline for clean shell prompt
            break
        except Exception as e:
            print(f"Error inesperado: {e}")


if __name__ == "__main__":
    asyncio.run(main())
