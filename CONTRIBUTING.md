# Contribuir a Argos

¡Gracias por tu interés en contribuir a Argos! Este documento te guiará a través del proceso.

## Código de Conducta

Este proyecto sigue nuestro [Código de Conducta](CODE_OF_CONDUCT.md). Al participar, aceptas cumplirlo.

---

## Configuración del Entorno de Desarrollo

```bash
# 1. Haz fork y clona el repositorio
git clone https://github.com/TU_USUARIO/Argos.git
cd Argos

# 2. Crea y activa un entorno virtual
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 3. Instala las dependencias incluyendo herramientas de desarrollo
pip install -e ".[dev,search]"

# 4. Instala los pre-commit hooks (ejecutan ruff automáticamente antes de cada commit)
pre-commit install
```

---

## Ejecutar los Tests

```bash
# Todos los tests
pytest

# Con reporte de cobertura
pytest --cov --cov-report=term-missing

# Un archivo específico
pytest tests/test_validator.py -v

# Solo tests rápidos (sin Ollama)
pytest -m "not slow"
```

Los tests NO requieren Ollama. Se mockea el LLM donde sea necesario.

---

## Estilo de Código

Usamos **Ruff** para linting y formateo. Se ejecuta automáticamente vía pre-commit, pero puedes correrlo manualmente:

```bash
# Verificar y auto-corregir errores de lint
ruff check . --fix

# Formatear código
ruff format .

# Verificar sin modificar
ruff check . && ruff format --check .
```

---

## Mensajes de Commit

Seguimos [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/):

| Tipo | Cuándo usarlo |
|------|---------------|
| `feat:` | Nueva funcionalidad |
| `fix:` | Corrección de bug |
| `docs:` | Cambios en documentación |
| `test:` | Añadir o corregir tests |
| `refactor:` | Refactoring sin cambio funcional |
| `chore:` | Mantenimiento, dependencias, CI |

Ejemplo: `feat: add Wikipedia as optional search source`

---

## Estructura del Proyecto

```
main.py          — CLI y punto de entrada
config.py        — Variables de entorno y constantes
state.py         — AgentState (estado del grafo)
graph.py         — Definición del StateGraph con LangGraph
models/
  schemas.py     — Modelos Pydantic (Source, Finding, ResearchReport, etc.)
  prompts.py     — Prompts del sistema para cada nodo LLM
nodes/
  classifier.py  — Detecta modo: investigación o debate
  decomposer.py  — Descompone la pregunta en subpreguntas
  searcher.py    — Búsqueda paralela en múltiples fuentes
  validator.py   — Valida y filtra fuentes académicas
  writer.py      — Sintetiza el reporte final
tools/
  semantic_scholar.py — API de Semantic Scholar
  ddg_search.py       — DuckDuckGo (filtrado a dominios .edu)
  exa_search.py       — Exa API (opcional)
  tavily_search.py    — Tavily API (opcional)
  pdf_parser.py       — Parsing local de PDFs
tests/           — Suite de tests (sin Ollama)
docs/            — Documentación adicional
```

---

## Reporte de Bugs

Si encuentras un error, abre un [Issue](https://github.com/ddzendreros/Argos/issues/new?template=bug_report.md) con:

1. El comportamiento esperado
2. El comportamiento real y el error completo
3. Pasos para reproducirlo
4. Versión de Python, Ollama, y modelo LLM

## Propuestas de Funcionalidades

Abre un [Issue](https://github.com/ddzendreros/Argos/issues/new?template=feature_request.md) etiquetado como *enhancement* describiendo el problema que resuelve.

## Pull Requests

1. Haz un fork y crea una rama: `git checkout -b feat/mi-nueva-feature`
2. Implementa los cambios con tests
3. Asegúrate de que `ruff check .` y `pytest` pasen
4. Actualiza `CHANGELOG.md` en la sección `[Unreleased]`
5. Abre el PR usando el template disponible
