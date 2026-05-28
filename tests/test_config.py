"""Tests para config.py — valores por defecto y estructura de configuración."""

import config


class TestConfigDefaults:
    def test_ollama_base_url_not_empty(self):
        assert config.OLLAMA_BASE_URL
        assert "localhost" in config.OLLAMA_BASE_URL or "11434" in config.OLLAMA_BASE_URL

    def test_ollama_model_not_empty(self):
        assert config.OLLAMA_MODEL
        assert isinstance(config.OLLAMA_MODEL, str)

    def test_max_search_results_is_positive_int(self):
        assert isinstance(config.MAX_SEARCH_RESULTS, int)
        assert config.MAX_SEARCH_RESULTS > 0

    def test_max_retries_is_non_negative(self):
        assert isinstance(config.MAX_RETRIES, int)
        assert config.MAX_RETRIES >= 0

    def test_search_timeout_is_positive(self):
        assert isinstance(config.SEARCH_TIMEOUT, float)
        assert config.SEARCH_TIMEOUT > 0

    def test_allowed_domains_not_empty(self):
        assert len(config.ALLOWED_DOMAINS) > 0

    def test_allowed_domains_contains_key_sites(self):
        key_sites = {"arxiv.org", "semanticscholar.org", "pubmed.ncbi.nlm.nih.gov"}
        for site in key_sites:
            assert site in config.ALLOWED_DOMAINS, f"{site} should be in ALLOWED_DOMAINS"

    def test_allowed_suffixes_not_empty(self):
        assert len(config.ALLOWED_SUFFIXES) > 0

    def test_allowed_suffixes_contains_edu(self):
        assert ".edu" in config.ALLOWED_SUFFIXES

    def test_exa_api_key_is_string(self):
        assert isinstance(config.EXA_API_KEY, str)

    def test_tavily_api_key_is_string(self):
        assert isinstance(config.TAVILY_API_KEY, str)
