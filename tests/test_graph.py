"""Tests para la función de enrutamiento should_retry_search en graph.py."""

from models.schemas import Source
from state import AgentState


def _source(url: str, is_valid: bool = False) -> Source:
    return Source(
        authors="A",
        year=2023,
        title="T",
        venue="V",
        url=url,
        domain=url.split("/")[2] if "//" in url else url,
        is_valid=is_valid,
    )


# Importamos la función aquí para evitar que se ejecute la compilación del grafo
# antes de que los módulos pesados estén disponibles en CI.
def _get_fn():
    from graph import should_retry_search

    return should_retry_search


class TestShouldRetrySearch:
    def test_retry_when_few_valid_and_pending_invalid(self):
        fn = _get_fn()
        invalid = _source("https://medium.com/a")
        state = AgentState(
            user_message="Q",
            candidate_sources=[invalid],
            validated_sources=[],
            retry_counts={},
        )
        assert fn(state) == "retry"

    def test_continue_when_enough_valid_sources(self):
        fn = _get_fn()
        valid_sources = [_source(f"https://arxiv.org/abs/{i}", is_valid=True) for i in range(3)]
        state = AgentState(
            user_message="Q",
            candidate_sources=[],
            validated_sources=valid_sources,
            retry_counts={},
        )
        assert fn(state) == "continue"

    def test_continue_when_retries_exhausted(self):
        fn = _get_fn()
        invalid = _source("https://medium.com/a")
        state = AgentState(
            user_message="Q",
            candidate_sources=[invalid],
            validated_sources=[],
            retry_counts={invalid.url: 2},  # >= 2 retries already done
        )
        assert fn(state) == "continue"

    def test_continue_when_no_candidates(self):
        fn = _get_fn()
        state = AgentState(
            user_message="Q",
            candidate_sources=[],
            validated_sources=[],
            retry_counts={},
        )
        assert fn(state) == "continue"

    def test_retry_threshold_is_three(self):
        """Con 2 fuentes válidas y una inválida pendiente → retry."""
        fn = _get_fn()
        valid = [_source(f"https://arxiv.org/abs/{i}", is_valid=True) for i in range(2)]
        invalid = _source("https://medium.com/b")
        state = AgentState(
            user_message="Q",
            candidate_sources=[invalid],
            validated_sources=valid,
            retry_counts={},
        )
        assert fn(state) == "retry"
