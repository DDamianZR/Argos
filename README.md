# 🏛️ Argos — Agente Investigador Académico

[![CI](https://github.com/ddzendreros/Argos/actions/workflows/ci.yml/badge.svg)](https://github.com/ddzendreros/Argos/actions/workflows/ci.yml)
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
   git clone https://github.com/ddzendreros/Argos.git
   cd Argos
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

Antes de ejecutar, asegúrate de que Ollama esté corriendo en segundo plano. En Windows suele iniciarse solo; en Linux/macOS puedes lanzarlo con `ollama serve`.

### Modo interactivo

```bash
python main.py
```

Prueba con:

- **Modo Investigación**: `¿Cuáles son los efectos a largo plazo del ayuno intermitente en la microbiota intestinal?`
- **Modo Debate**: `Creo que la inteligencia artificial va a reemplazar a los programadores en 5 años.`

### Flags de la CLI

| Flag | Descripción |
|---|---|
| `-q`, `--query` | Ejecuta una consulta directamente y sale (modo no interactivo). |
| `-o`, `--output` | Guarda el reporte como archivo Markdown en la ruta indicada. |
| `-m`, `--model` | Modelo de Ollama a usar (sobreescribe `OLLAMA_MODEL` del `.env`). |
| `-v`, `--verbose` | Muestra logs INFO en consola (por defecto sólo WARNING). |
| `--version` | Imprime la versión de Argos. |

Ejemplos:

```bash
# Una sola consulta, reporte guardado a archivo
python main.py -q "efectos del ejercicio en la memoria" -o reporte.md

# Cambiar el modelo Ollama sin editar .env
python main.py -m mistral

# Ver los pasos del pipeline en la consola
python main.py -v
```

### Ejemplo de output

```markdown
## ¿De qué va esto?
Básicamente estás preguntando si el ayuno intermitente cambia la composición
de tu microbiota. La evidencia sugiere que sí, y de forma dependiente del
tiempo de restricción.

## Lo que encontré
- El ayuno de 16h aumenta la diversidad bacteriana en modelos animales (Zhang et al., 2020)
- Se observa mayor abundancia de Akkermansia muciniphila tras 8 semanas (Li et al., 2022)
- Los efectos revierten al reanudar la ingesta continua (Patel & Gomez, 2023)

## Lo que todavía no está claro
- Falta evidencia en humanos con seguimiento > 12 meses
- Los efectos en microbiota infantil no están caracterizados

## Fuentes que usé
1. Zhang, X. et al. (2020). Intermittent fasting and gut microbiota. Nature Reviews Gastroenterology. https://…
```

## 🐛 Troubleshooting

**`❌ No se puede conectar a Ollama en http://localhost:11434`**
Ollama no está corriendo. En Windows abre la app; en Linux/macOS: `ollama serve`.

**`❌ El modelo 'llama3' no está instalado en Ollama`**
Descarga el modelo: `ollama pull llama3`. Cualquier otro modelo también sirve — pásalo con `-m mistral`, `-m qwen2.5`, etc.

**El reporte dice "No pude generar un reporte con base sólida"**
Es honesto: no se encontraron fuentes académicas suficientes para tu consulta. Reformula con términos más específicos o intenta la consulta en inglés (hay más literatura indexada).

**Las búsquedas son muy lentas / no encuentran nada**
Verifica tu conexión a internet — Argos consulta Semantic Scholar, arXiv, PubMed, CrossRef y DuckDuckGo. Puedes limitar `MAX_SEARCH_RESULTS` en `.env` para acelerar.

**Ollama responde pero el reporte tarda mucho**
Usa un modelo más pequeño (`-m llama3.2:3b` o `-m qwen2.5:3b`). La inferencia local escala con el tamaño del modelo.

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

- **Fully Local & Private**: Uses local LLMs via Ollama. Your queries never leave your machine by default.
- **Orchestrated Workflow**: Classifies, decomposes, searches, validates, and writes autonomously using LangGraph.
- **Reliable Sources**: Searches Semantic Scholar and restricts web results to academic domains.
- **Debate Mode**: Takes an evidence-based stance to contrast a thesis you propose.
- **Full Transparency**: Cites the exact sources used for every claim.

## ⚙️ Quick Start

```bash
git clone https://github.com/ddzendreros/Argos.git
cd Argos
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e ".[dev,search]"
cp .env.example .env
python main.py
```

## 🖥️ CLI Flags

| Flag | Description |
|---|---|
| `-q`, `--query` | Run a single query and exit (non-interactive mode). |
| `-o`, `--output` | Save the report as a Markdown file to the given path. |
| `-m`, `--model` | Ollama model to use (overrides `OLLAMA_MODEL` in `.env`). |
| `-v`, `--verbose` | Show INFO logs (default is WARNING only). |
| `--version` | Print the Argos version. |

```bash
python main.py -q "effects of exercise on memory" -o report.md
python main.py -m mistral
```

## 🐛 Troubleshooting

- **`❌ Cannot connect to Ollama`** → start Ollama (`ollama serve` or open the app).
- **`❌ Model 'llama3' is not installed`** → `ollama pull llama3` (or any other model with `-m <name>`).
- **Report says "No pude generar un reporte con base sólida"** → not enough academic sources found. Try more specific terminology or English queries.
- **Slow inference** → use a smaller model: `-m llama3.2:3b` or `-m qwen2.5:3b`.

See the Spanish section above for the full guide and architecture details.
