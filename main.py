import asyncio
import logging
import argparse
import sys
import httpx
from graph import graph
from state import AgentState
from config import OLLAMA_BASE_URL, OLLAMA_MODEL

logger = logging.getLogger(__name__)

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
        return result["final_report"]
    except Exception as e:
        logger.error(f"Error durante la ejecución del grafo: {e}")
        return f"Ocurrió un error: {e}"

async def main():
    parser = argparse.ArgumentParser(description="Argos - Agente Investigador Académico")
    parser.add_argument("--query", "-q", type=str, help="Ejecutar una consulta directamente y salir")
    args = parser.parse_args()

    await check_ollama()

    if args.query:
        report = await run_argos(args.query)
        print("\n" + "="*50 + "\n")
        print(report)
        print("\n" + "="*50)
        return

    print("🏛️ Argos - Agente Investigador Académico")
    print(f"Usando modelo: {OLLAMA_MODEL}")
    print("Escribe tu pregunta o tesis. (Escribe 'salir' para terminar)")
    
    while True:
        try:
            query = input("\n🏛️ Argos > ")
            if query.lower() in ['salir', 'exit', 'quit']:
                break
            if not query.strip():
                continue
                
            report = await run_argos(query)
            print("\n" + "="*50 + "\n")
            print(report)
            print("\n" + "="*50)
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error inesperado: {e}")

if __name__ == "__main__":
    # Configurar logging silencioso por defecto a menos que se configure en .env
    asyncio.run(main())
