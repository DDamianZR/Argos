# 🏛️ Argos — Agente Investigador Académico

[![CI](https://github.com/DDamianZR/argos/actions/workflows/ci.yml/badge.svg)](https://github.com/DDamianZR/argos/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Code style: ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Argos es un agente de investigación académica impulsado por IA que funciona de manera 100% local. Utiliza un flujo de trabajo basado en grafos para descomponer consultas complejas, buscar literatura en repositorios académicos, validar fuentes y redactar reportes detallados y referenciados.

[English Documentation](#english-documentation)

---

## 🚀 Características

- **Totalmente Local y Privado**: Utiliza modelos de lenguaje locales a través de Ollama. No expone tus consultas a APIs de terceros por defecto.
- **Flujo de Trabajo Orquestado**: Clasifica, descompone, busca, valida y redacta de manera autónoma usando LangGraph.
- **Fuentes Confiables**: Busca en Semantic Scholar y restringe resultados web (vía DuckDuckGo) a dominios académicos (`.edu`, `arxiv.org`, `pubmed.ncbi.nlm.nih.gov`, etc.).
- **Modo Debate**: Puede tomar una postura basada en la evidencia científica para contrastar una tesis que propongas.
- **Transparencia Total**: Cita las fuentes exactas de donde extrae cada afirmación.

## 🛠️ Arquitectura

La arquitectura de Argos está diseñada como una máquina de estados orquestada por LangGraph:

1. **Clasificador**: Determina si es una consulta general (modo investigación) o una afirmación a contrastar (modo debate).
2. **Descomponedor**: Divide la pregunta principal en subpreguntas más específicas.
3. **Buscador**: Lanza búsquedas en paralelo (Semantic Scholar, DuckDuckGo) por cada subpregunta.
4. **Validador**: Filtra los resultados para asegurar que sean fuentes académicas y confiables.
5. **Escritor**: Sintetiza toda la información validada en un reporte claro y referenciado.

```mermaid
graph LR
    A([🏛️ Consulta]) --> B(Clasificador)
    B --> C(Descomponedor)
    C --> D(Buscador)
    D --> E(Validador)
    E -->|Fuentes insuficientes| D
    E -->|OK| F(Escritor)
    F --> G([📄 Reporte])
```

> Para detalles técnicos completos, consulta [docs/architecture.md](docs/architecture.md).

## 📋 Requisitos Previos

- Python 3.11 o superior.
- [Ollama](https://ollama.com/) instalado y en ejecución en tu máquina.
- Modelo LLM descargado en Ollama (por defecto: `llama3`). Para descargarlo, ejecuta: `ollama run llama3`.

## ⚙️ Instalación

1. Clona este repositorio:

   ```bash
   git clone https://github.com/tu-usuario/argos.git
   cd argos
   ```

2. Crea y activa un entorno virtual:

   ```bash
   python -m venv venv
   # En Windows:
   venv\Scripts\activate
   # En Linux/macOS:
   source venv/bin/activate
   ```

3. Instala las dependencias:

   ```bash
   # Instalación recomendada (incluye herramientas de desarrollo):
   pip install -e ".[dev,search]"

   # O instalación mínima de producción:
   pip install -r requirements.txt
   ```

4. Configura el entorno:
   Copia el archivo de ejemplo `.env.example` a `.env` y ajusta las variables si es necesario (el uso por defecto no requiere APIs externas de pago).
   ```bash
   cp .env.example .env
   ```

## 🎮 Uso

Ejecuta el script principal:

```bash
python main.py
```

El sistema te mostrará un prompt. Puedes intentar:

- **Modo Investigación**: "¿Cuáles son los efectos a largo plazo del ayuno intermitente en la microbiota intestinal?"
- **Modo Debate**: "Creo que la inteligencia artificial va a reemplazar a los programadores en 5 años."

## 🔧 Uso con Docker

Si prefieres no instalar dependencias localmente:

```bash
# Levanta Ollama + Argos con docker compose
docker compose up -d ollama
docker compose run --rm argos
```

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor revisa [CONTRIBUTING.md](CONTRIBUTING.md) para más detalles.

## 🔒 Seguridad

Para reportar vulnerabilidades de seguridad, consulta [SECURITY.md](SECURITY.md).

## 📜 Changelog

El historial de cambios está en [CHANGELOG.md](CHANGELOG.md).

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Consulta el archivo [LICENSE](LICENSE) para más detalles.

---

<a id="english-documentation"></a>

# 🏛️ Argos — Academic Research Agent

Argos is an AI-powered academic research agent that runs 100% locally. It uses a graph-based workflow to decompose complex queries, search literature in academic repositories, validate sources, and write detailed, referenced reports.

## 🚀 Features

- **Fully Local & Private**: Uses local LLMs via Ollama.
- **Orchestrated Workflow**: Classifies, decomposes, searches, validates, and writes autonomously using LangGraph.
- **Reliable Sources**: Searches Semantic Scholar and restricts web results to academic domains.
- **Debate Mode**: Can take an evidence-based stance to contrast a thesis you propose.
- **Full Transparency**: Cites the exact sources.

See installation instructions in the Spanish section. Run with `python main.py`.

Paso 1: Iniciar y preparar Ollama
Iniciar la aplicación: En Windows, Ollama suele ejecutarse automáticamente en segundo plano (puedes ver su icono en la barra de tareas, al lado del reloj). Si no está corriendo, búscalo en el menú Inicio de Windows como Ollama y ejecútalo. (Alternativamente, puedes abrir una terminal y ejecutar ollama serve, pero abrir la aplicación es lo más sencillo).

Descargar/Verificar el modelo: Abre una terminal (PowerShell o CMD) y asegúrate de tener descargado el modelo llama3 (que es el configurado en tu archivo

.env
):

powershell
ollama run llama3
(Si ya lo tienes, iniciará un chat en la terminal del cual puedes salir escribiendo /bye. Si no lo tienes, comenzará a descargarse).

Paso 2: Ejecutar el agente Argos
Abre una terminal nueva en Windows (por ejemplo, PowerShell) y ejecuta los siguientes comandos en orden:

Navegar a la carpeta del proyecto:

powershell
cd "c:\Users\damia\Documents\Proyectos\Argos - copia"
Activar el entorno virtual de Python:

powershell
.\venv\Scripts\activate
(Verás que aparece (venv) al inicio de la línea de comandos indicando que se activó correctamente).

Instalar dependencias (solo si es la primera vez que lo configuras):

powershell
pip install -r requirements.txt
Iniciar el agente:

powershell
python main.py
