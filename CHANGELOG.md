# Changelog

Todos los cambios notables de este proyecto serán documentados aquí.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es/1.1.0/),
y este proyecto adhiere a [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- CLI: flags `--output/-o` para guardar el reporte como Markdown, `--model/-m` para elegir modelo Ollama en runtime, `--verbose/-v` para elevar el nivel de log, y `--version`.
- Verificación de que el modelo solicitado esté instalado en Ollama (`/api/tags`), con mensaje accionable si falta.
- README: sección de troubleshooting, ejemplo de output real y tabla de flags CLI (en español e inglés).
- `docs/architecture.md`: actualizado con el nodo Revisor Crítico y las 6 fuentes de búsqueda reales (Semantic Scholar, arXiv, PubMed, CrossRef, DuckDuckGo, Exa/Tavily).

### Changed
- El writer devuelve un mensaje honesto (`## No pude generar un reporte con base sólida`) cuando no hay fuentes validadas o evidencia empírica, en vez de invocar al LLM sin material — reduce alucinaciones.
- Logging silencioso por defecto (WARNING) en la CLI; usa `-v` para ver INFO.
- Modelo por defecto en `config.py` alineado a `llama3` para coincidir con `.env.example`, Docker y la documentación.
- Los nodos ahora resuelven `OLLAMA_MODEL` y `OLLAMA_BASE_URL` en tiempo de llamada (vía atributo del módulo `config`) en vez de al importar, para que `--model` funcione.

### Fixed
- Contador global de reintentos de búsqueda (`search_retries`) que evita loops infinitos si el validador nunca queda satisfecho.
- `save_to_history` ya no silencia excepciones con `except: pass`: usa logging apropiado y captura tipos específicos.
- `.gitignore` extendido para cubrir caches de tooling, secretos comunes, artefactos runtime y directorios locales de asistentes IA.
- URLs unificadas a `github.com/ddzendreros/Argos` en `pyproject.toml`, `CHANGELOG.md`, `CONTRIBUTING.md` y README.

## [0.1.0] - 2026-05-27

### Added
- Lanzamiento inicial de Argos como agente de investigación académica
- Flujo de trabajo orquestado con LangGraph: Clasificador → Descomponedor → Buscador → Validador → Escritor
- Dos modos de operación: **Investigación** (informes académicos) y **Debate** (análisis de tesis)
- Integración con Semantic Scholar API (gratuita, sin clave)
- Búsqueda académica filtrada via DuckDuckGo (`.edu`, `arxiv.org`, `pubmed`, etc.)
- Soporte opcional para Exa y Tavily (búsqueda avanzada con API key)
- Validación de fuentes con whitelist de dominios académicos y verificación HTTPS
- Lógica de reintento automático si las fuentes validadas son insuficientes
- Parsing local de PDFs académicos con PyMuPDF4LLM (multi-columna, formato IEEE/arXiv)
- Interfaz CLI interactiva y modo `--query` para uso no interactivo
- Verificación de salud de Ollama al iniciar
- Salida estructurada en Markdown con citas APA
- Configuración 100% local via variables de entorno (sin APIs de pago por defecto)
- Documentación completa: README bilingüe (ES/EN), arquitectura, guía de contribución
- Suite de 93 tests unitarios (sin necesidad de Ollama en CI)
- Soporte de packaging moderno con `pyproject.toml`
- Configuración de CI/CD con GitHub Actions (lint + tests en Python 3.11/3.12)
- Docker y docker-compose para despliegue containerizado
- Pre-commit hooks con Ruff para calidad de código

[Unreleased]: https://github.com/ddzendreros/Argos/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/ddzendreros/Argos/releases/tag/v0.1.0
