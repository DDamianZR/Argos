# Changelog

Todos los cambios notables de este proyecto serán documentados aquí.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es/1.1.0/),
y este proyecto adhiere a [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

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
