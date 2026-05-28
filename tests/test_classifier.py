"""Tests para nodes/classifier.py — rama de fallback heurístico (sin Ollama)."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from state import AgentState


def _mock_ollama_failing(monkeypatch):
    """Parchea ChatOllama para que lance una excepción, forzando el fallback."""

    class _FailingLLM:
        def __init__(self, **kwargs):
            pass

        def with_structured_output(self, schema):
            mock = MagicMock()
            mock.ainvoke = AsyncMock(side_effect=RuntimeError("Ollama no disponible"))
            return mock

    monkeypatch.setattr("nodes.classifier.ChatOllama", _FailingLLM)


class TestClassifierFallback:
    @pytest.mark.asyncio
    async def test_fallback_debate_opinas(self, monkeypatch):
        _mock_ollama_failing(monkeypatch)
        from nodes.classifier import classify_mode

        state = AgentState(user_message="¿Qué opinas sobre la IA?")
        result = await classify_mode(state)
        assert result["mode"] == "debate"

    @pytest.mark.asyncio
    async def test_fallback_debate_creo(self, monkeypatch):
        _mock_ollama_failing(monkeypatch)
        from nodes.classifier import classify_mode

        state = AgentState(user_message="Creo que la IA reemplazará a los programadores")
        result = await classify_mode(state)
        assert result["mode"] == "debate"

    @pytest.mark.asyncio
    async def test_fallback_debate_defiende(self, monkeypatch):
        _mock_ollama_failing(monkeypatch)
        from nodes.classifier import classify_mode

        state = AgentState(user_message="Defiende la idea de que el café es bueno")
        result = await classify_mode(state)
        assert result["mode"] == "debate"

    @pytest.mark.asyncio
    async def test_fallback_debate_refuta(self, monkeypatch):
        _mock_ollama_failing(monkeypatch)
        from nodes.classifier import classify_mode

        state = AgentState(user_message="Refuta esto: el ejercicio no sirve para nada")
        result = await classify_mode(state)
        assert result["mode"] == "debate"

    @pytest.mark.asyncio
    async def test_fallback_debate_argumenta(self, monkeypatch):
        _mock_ollama_failing(monkeypatch)
        from nodes.classifier import classify_mode

        state = AgentState(user_message="Argumenta en contra del veganismo")
        result = await classify_mode(state)
        assert result["mode"] == "debate"

    @pytest.mark.asyncio
    async def test_fallback_investigacion_default(self, monkeypatch):
        _mock_ollama_failing(monkeypatch)
        from nodes.classifier import classify_mode

        state = AgentState(user_message="¿Cuáles son los efectos del ayuno intermitente?")
        result = await classify_mode(state)
        assert result["mode"] == "investigacion"

    @pytest.mark.asyncio
    async def test_fallback_case_insensitive(self, monkeypatch):
        _mock_ollama_failing(monkeypatch)
        from nodes.classifier import classify_mode

        state = AgentState(user_message="CREO que el cambio climático es una mentira")
        result = await classify_mode(state)
        assert result["mode"] == "debate"

    @pytest.mark.asyncio
    async def test_fallback_investigacion_returns_main_question(self, monkeypatch):
        _mock_ollama_failing(monkeypatch)
        from nodes.classifier import classify_mode

        msg = "¿Cómo funciona el aprendizaje automático?"
        state = AgentState(user_message=msg)
        result = await classify_mode(state)
        assert result["main_question"] == msg
