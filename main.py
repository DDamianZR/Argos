import argparse
import asyncio
import datetime
import json
import logging
import os
import sys

import httpx

from config import OLLAMA_BASE_URL, OLLAMA_MODEL
from graph import graph
from state import AgentState

logger = logging.getLogger(__name__)


def save_to_history(query: str, report: str, sources: list):
    """Guarda la consulta, el reporte y las fuentes validadas en un archivo JSON local."""
    history_file = "research_history.json"
    history_data = []

    if os.path.exists(history_file):
        try:
            with open(history_file, "r", encoding="utf-8") as f:
                history_data = json.load(f)
        except Exception:
            pass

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
                "venue": s.venue
            }
            for s in sources
        ]
    }
    history_data.append(history_entry)

    try:
        with open(history_file, "w", encoding="utf-8") as f:
            json.dump(history_data, f, ensure_ascii=False, indent=2)
        logger.info(f"Historial de investigación guardado en {history_file}")
    except Exception as e:
        logger.error(f"Error al guardar historial: {e}")


async def check_ollama():
    """Verifica si Ollama está corriendo."""
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(OLLAMA_BASE_URL, timeout=2.0)
            if resp.status_code != 200:
                print(f"⚠️ Advertencia: Ollama respondió con status {resp.status_code}")
    except Exception:
        print(f"❌ Error: No se puede conectar a Ollama en {OLLAMA_BASE_URL}")
        print("Por favor, asegúrate de que Ollama esté corriendo antes de usar Argos.")
        sys.exit(1)


async def run_argos(user_message: str) -> str:
    initial_state = AgentState(user_message=user_message)
    print("Iniciando análisis... (esto puede tomar un momento)")

    try:
        result = await graph.ainvoke(initial_state)
        # Guardar en el historial local
        save_to_history(user_message, result.get("final_report", ""), result.get("validated_sources", []))
        return result["final_report"]
    except Exception as e:
        logger.error(f"Error durante la ejecución del grafo: {e}")
        return f"Ocurrió un error: {e}"


async def main():
    if sys.platform.startswith("win"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass

    parser = argparse.ArgumentParser(description="Argos - Agente Investigador Académico")
    parser.add_argument("--query", "-q", type=str, help="Ejecutar una consulta directamente y salir")
    args = parser.parse_args()

    await check_ollama()

    if args.query:
        report = await run_argos(args.query)
        print("\n" + "=" * 50 + "\n")
        print(report)
        print("\n" + "=" * 50)
        return

    print("🏛️ Argos - Agente Investigador Académico")
    print(f"Usando modelo: {OLLAMA_MODEL}")
    print("Escribe tu pregunta o tesis. (Escribe 'salir' para terminar)")

    while True:
        try:
            query = input("\n🏛️ Argos > ")
            if query.lower() in ["salir", "exit", "quit"]:
                break
            if not query.strip():
                continue

            report = await run_argos(query)
            print("\n" + "=" * 50 + "\n")
            print(report)
            print("\n" + "=" * 50)

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error inesperado: {e}")


if __name__ == "__main__":
    # Configurar logging silencioso por defecto a menos que se configure en .env
    asyncio.run(main())
