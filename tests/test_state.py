"""Tests para state.py — AgentState."""

import pytest
from pydantic import ValidationError

from state import AgentState


class TestAgentState:
    def test_minimal_creation(self):
        state = AgentState(user_message="Hola")
        assert state.user_message == "Hola"

    def test_all_defaults(self):
        state = AgentState(user_message="Test")
        assert state.mode is None
        assert state.main_question == ""
        assert state.thesis == ""
        assert state.subquestions == []
        assert state.candidate_sources == []
        assert state.validated_sources == []
        assert state.evidence_map == {}
        assert state.confidence_level == "alta"
        assert state.gaps == []
        assert state.retry_counts == {}
        assert state.final_report == ""

    def test_valid_mode_investigacion(self):
        state = AgentState(user_message="Test", mode="investigacion")
        assert state.mode == "investigacion"

    def test_valid_mode_debate(self):
        state = AgentState(user_message="Test", mode="debate")
        assert state.mode == "debate"

    def test_invalid_mode_raises(self):
        with pytest.raises(ValidationError):
            AgentState(user_message="Test", mode="invalido")

    def test_confidence_level_alta(self):
        state = AgentState(user_message="X", confidence_level="alta")
        assert state.confidence_level == "alta"

    def test_confidence_level_media(self):
        state = AgentState(user_message="X", confidence_level="media")
        assert state.confidence_level == "media"

    def test_confidence_level_baja(self):
        state = AgentState(user_message="X", confidence_level="baja")
        assert state.confidence_level == "baja"

    def test_invalid_confidence_raises(self):
        with pytest.raises(ValidationError):
            AgentState(user_message="X", confidence_level="ninguna")

    def test_user_message_required(self):
        with pytest.raises(ValidationError):
            AgentState()
