"""Fixtures compartidas para los tests de Argos."""

import pytest

from models.schemas import Source
from state import AgentState


@pytest.fixture
def valid_source():
    return Source(
        authors="Kumar, A.",
        year=2023,
        title="A Study on Intermittent Fasting",
        venue="Nature",
        url="https://arxiv.org/abs/1234.5678",
        domain="arxiv.org",
        is_valid=True,
    )


@pytest.fixture
def invalid_source_bad_domain():
    return Source(
        authors="Smith, B.",
        year=2022,
        title="Blog Post About Science",
        venue="",
        url="https://medium.com/some-article",
        domain="medium.com",
    )


@pytest.fixture
def invalid_source_http():
    return Source(
        authors="Jones, C.",
        year=2021,
        title="Old Paper",
        venue="Journal of Science",
        url="http://arxiv.org/abs/9999",
        domain="arxiv.org",
    )


@pytest.fixture
def author_profile_source():
    return Source(
        authors="Lee, D.",
        year=2020,
        title="Author Profile",
        venue="",
        url="https://semanticscholar.org/author/12345",
        domain="semanticscholar.org",
    )


@pytest.fixture
def sample_state():
    return AgentState(user_message="¿Cuáles son los efectos del ayuno intermitente?")


@pytest.fixture
def state_with_candidates(valid_source, invalid_source_bad_domain, invalid_source_http, author_profile_source):
    return AgentState(
        user_message="¿Cuáles son los efectos del ayuno intermitente?",
        candidate_sources=[valid_source, invalid_source_bad_domain, invalid_source_http, author_profile_source],
    )
