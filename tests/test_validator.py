"""Tests para nodes/validator.py — lógica pura, sin LLM ni red."""

from unittest.mock import AsyncMock, MagicMock
import pytest

from config import ALLOWED_DOMAINS, ALLOWED_SUFFIXES
from models.schemas import Source
from nodes.validator import is_domain_allowed, validate_sources, ExtractedFindingsList
from state import AgentState

# ---------------------------------------------------------------------------
# Mocks de red y LLM para aislar los tests de lógica
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def mock_dependencies(monkeypatch):
    # Mock de la función de descarga de contenido
    async def mock_fetch(source):
        return source.abstract or "mocked content"
    monkeypatch.setattr("nodes.validator.fetch_source_content", mock_fetch)

    # Mock de ChatOllama para la extracción estructurada de evidencias
    class MockLLM:
        def __init__(self, **kwargs):
            pass
        def with_structured_output(self, schema):
            mock = MagicMock()
            mock.ainvoke = AsyncMock(return_value=ExtractedFindingsList(findings=[]))
            return mock
            
    monkeypatch.setattr("nodes.validator.ChatOllama", MockLLM)


# ---------------------------------------------------------------------------
# Tests de is_domain_allowed
# ---------------------------------------------------------------------------


class TestIsDomainAllowed:
    def test_exact_domain_match_arxiv(self):
        assert is_domain_allowed("arxiv.org") is True

    def test_exact_domain_match_pubmed(self):
        assert is_domain_allowed("pubmed.ncbi.nlm.nih.gov") is True

    def test_exact_domain_match_semanticscholar(self):
        assert is_domain_allowed("semanticscholar.org") is True

    def test_edu_suffix(self):
        assert is_domain_allowed("mit.edu") is True

    def test_edu_suffix_subdomain(self):
        assert is_domain_allowed("library.stanford.edu") is True

    def test_ac_uk_suffix(self):
        assert is_domain_allowed("oxford.ac.uk") is True

    def test_unam_suffix(self):
        assert is_domain_allowed("fciencias.unam.mx") is True

    def test_gob_mx_suffix(self):
        assert is_domain_allowed("datos.gob.mx") is True

    def test_disallowed_domain_medium(self):
        assert is_domain_allowed("medium.com") is False

    def test_disallowed_domain_reddit(self):
        assert is_domain_allowed("reddit.com") is False

    def test_disallowed_domain_wikipedia(self):
        assert is_domain_allowed("wikipedia.org") is False

    def test_empty_domain(self):
        assert is_domain_allowed("") is False

    def test_partial_match_does_not_pass(self):
        """'notarxiv.org' no está en ALLOWED_DOMAINS ni termina con sufijos."""
        assert is_domain_allowed("notarxiv.org") is False

    @pytest.mark.parametrize("domain", ALLOWED_DOMAINS)
    def test_all_allowed_domains_pass(self, domain):
        assert is_domain_allowed(domain) is True

    @pytest.mark.parametrize(
        "domain",
        [f"test{suffix}" for suffix in ALLOWED_SUFFIXES],
    )
    def test_all_allowed_suffixes_pass(self, domain):
        assert is_domain_allowed(domain) is True


# ---------------------------------------------------------------------------
# Tests de validate_sources
# ---------------------------------------------------------------------------


def _make_state(**kwargs) -> AgentState:
    defaults = {"user_message": "Test query"}
    defaults.update(kwargs)
    return AgentState(**defaults)


def _source(url: str, domain: str = "", **kwargs) -> Source:
    domain = domain or (url.split("/")[2] if "//" in url else url)
    return Source(
        authors=kwargs.get("authors", "Autor, A."),
        year=kwargs.get("year", 2023),
        title=kwargs.get("title", f"Título {url}"),
        venue=kwargs.get("venue", "Revista"),
        url=url,
        domain=domain,
    )


class TestValidateSources:
    @pytest.mark.asyncio
    async def test_valid_source_is_accepted(self):
        state = _make_state(candidate_sources=[_source("https://arxiv.org/abs/1234")])
        result = await validate_sources(state)
        assert len(result["validated_sources"]) == 1
        assert result["validated_sources"][0].is_valid is True

    @pytest.mark.asyncio
    async def test_http_url_is_rejected(self):
        state = _make_state(candidate_sources=[_source("http://arxiv.org/abs/1234")])
        result = await validate_sources(state)
        assert len(result["validated_sources"]) == 0
        assert result["validated_sources"] == []

    @pytest.mark.asyncio
    async def test_http_rejection_reason(self):
        src = _source("http://arxiv.org/abs/1234")
        state = _make_state(candidate_sources=[src])
        await validate_sources(state)
        assert src.rejection_reason == "URL no segura"

    @pytest.mark.asyncio
    async def test_bad_domain_is_rejected(self):
        state = _make_state(candidate_sources=[_source("https://medium.com/article", "medium.com")])
        result = await validate_sources(state)
        assert len(result["validated_sources"]) == 0

    @pytest.mark.asyncio
    async def test_bad_domain_rejection_reason(self):
        src = _source("https://medium.com/article", "medium.com")
        state = _make_state(candidate_sources=[src])
        await validate_sources(state)
        assert "Dominio no permitido" in src.rejection_reason

    @pytest.mark.asyncio
    async def test_author_profile_is_rejected(self):
        src = _source("https://semanticscholar.org/author/12345", "semanticscholar.org")
        state = _make_state(candidate_sources=[src])
        result = await validate_sources(state)
        assert len(result["validated_sources"]) == 0
        assert src.rejection_reason == "Es un perfil de autor"

    @pytest.mark.asyncio
    async def test_deduplication_same_url(self):
        """El mismo URL dos veces en candidate_sources solo aparece una vez en validated."""
        src1 = _source("https://arxiv.org/abs/1234")
        src2 = _source("https://arxiv.org/abs/1234")
        state = _make_state(candidate_sources=[src1, src2])
        result = await validate_sources(state)
        assert len(result["validated_sources"]) == 1

    @pytest.mark.asyncio
    async def test_already_validated_not_duplicated(self):
        """Una fuente ya en validated_sources no se duplica."""
        src = _source("https://arxiv.org/abs/9999")
        src.is_valid = True
        state = _make_state(candidate_sources=[src], validated_sources=[src])
        result = await validate_sources(state)
        assert len(result["validated_sources"]) == 1

    @pytest.mark.asyncio
    async def test_confidence_alta(self):
        sources = [_source(f"https://arxiv.org/abs/{i}") for i in range(5)]
        state = _make_state(candidate_sources=sources)
        result = await validate_sources(state)
        assert result["confidence_level"] == "alta"

    @pytest.mark.asyncio
    async def test_confidence_media(self):
        sources = [_source(f"https://arxiv.org/abs/{i}") for i in range(4)]
        state = _make_state(candidate_sources=sources)
        result = await validate_sources(state)
        assert result["confidence_level"] == "media"

    @pytest.mark.asyncio
    async def test_confidence_baja(self):
        sources = [_source("https://arxiv.org/abs/1"), _source("https://pubmed.ncbi.nlm.nih.gov/x")]
        state = _make_state(candidate_sources=sources)
        result = await validate_sources(state)
        assert result["confidence_level"] == "baja"

    @pytest.mark.asyncio
    async def test_confidence_baja_zero_sources(self):
        state = _make_state(candidate_sources=[])
        result = await validate_sources(state)
        assert result["confidence_level"] == "baja"

    @pytest.mark.asyncio
    async def test_retry_counts_incremented_on_rejection(self):
        src = _source("https://medium.com/article", "medium.com")
        state = _make_state(candidate_sources=[src])
        result = await validate_sources(state)
        assert result["retry_counts"].get(src.url, 0) == 1

    @pytest.mark.asyncio
    async def test_mixed_sources(self):
        """Mezcla de fuentes válidas e inválidas — solo las válidas pasan."""
        sources = [
            _source("https://arxiv.org/abs/1"),
            _source("https://medium.com/article", "medium.com"),
            _source("http://pubmed.ncbi.nlm.nih.gov/x"),
        ]
        state = _make_state(candidate_sources=sources)
        result = await validate_sources(state)
        assert len(result["validated_sources"]) == 1
        assert result["validated_sources"][0].url == "https://arxiv.org/abs/1"

    @pytest.mark.asyncio
    async def test_edu_domain_accepted(self):
        state = _make_state(candidate_sources=[_source("https://library.mit.edu/paper/123", "library.mit.edu")])
        result = await validate_sources(state)
        assert len(result["validated_sources"]) == 1

