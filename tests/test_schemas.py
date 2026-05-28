"""Tests para los modelos Pydantic en models/schemas.py."""

import pytest
from pydantic import ValidationError

from models.schemas import (
    DebateReport,
    Decomposition,
    Finding,
    FormattedSource,
    ResearchReport,
    Source,
)


class TestSource:
    def test_creation_with_defaults(self):
        s = Source(
            authors="García, M.",
            year=2022,
            title="Estudio de prueba",
            venue="Nature",
            url="https://arxiv.org/abs/1234",
            domain="arxiv.org",
        )
        assert s.is_valid is False
        assert s.rejection_reason is None

    def test_creation_with_all_fields(self):
        s = Source(
            authors="García, M.",
            year=2022,
            title="Estudio de prueba",
            venue="Nature",
            url="https://arxiv.org/abs/1234",
            domain="arxiv.org",
            is_valid=True,
            rejection_reason=None,
        )
        assert s.authors == "García, M."
        assert s.year == 2022
        assert s.is_valid is True

    def test_missing_required_fields(self):
        with pytest.raises(ValidationError):
            Source(authors="A", year=2020)  # Missing title, venue, url, domain

    def test_url_stored_as_given(self):
        """Source no valida el formato de URL — eso lo hace el validador."""
        s = Source(authors="A", year=2020, title="T", venue="V", url="ftp://bad", domain="bad.com")
        assert s.url == "ftp://bad"

    def test_is_valid_mutation(self):
        s = Source(authors="A", year=2020, title="T", venue="V", url="https://arxiv.org/x", domain="arxiv.org")
        s.is_valid = True
        s.rejection_reason = "algo"
        assert s.is_valid is True
        assert s.rejection_reason == "algo"


class TestFinding:
    def test_creation(self):
        f = Finding(text="El ayuno mejora la salud metabólica en adultos.", citation="(García, 2022)")
        assert "ayuno" in f.text
        assert "García" in f.citation

    def test_missing_fields(self):
        with pytest.raises(ValidationError):
            Finding(text="Solo texto sin cita")


class TestFormattedSource:
    def test_creation(self):
        fs = FormattedSource(full_citation="García, M. (2022). Estudio. Nature. https://arxiv.org")
        assert "García" in fs.full_citation

    def test_missing_field(self):
        with pytest.raises(ValidationError):
            FormattedSource()


class TestResearchReport:
    def test_full_creation(self):
        report = ResearchReport(
            de_que_va="Este estudio analiza el ayuno intermitente.",
            hallazgos=[Finding(text="Mejora la salud.", citation="(A, 2022)")],
            gaps=["Falta investigación en niños."],
            fuentes=[FormattedSource(full_citation="A. (2022). T. V. url")],
        )
        assert len(report.hallazgos) == 1
        assert report.comparativa is None

    def test_optional_comparativa_default(self):
        report = ResearchReport(
            de_que_va="Tema X.",
            hallazgos=[Finding(text="Hallazgo 1.", citation="(B, 2023)")],
            gaps=["Gap 1."],
            fuentes=[],
        )
        assert report.comparativa is None

    def test_comparativa_provided(self):
        report = ResearchReport(
            de_que_va="Comparación.",
            hallazgos=[],
            comparativa="| A | B |\n|---|---|\n| x | y |",
            gaps=[],
            fuentes=[],
        )
        assert report.comparativa is not None


class TestDebateReport:
    def test_full_creation(self):
        report = DebateReport(
            tesis="La IA reemplazará a los programadores.",
            evidencia="Algunos estudios señalan automatización parcial.",
            postura="La evidencia sugiere reemplazo parcial, no total.",
            puntos_debiles="El argumento ignora la adaptabilidad humana.",
            fuentes=[FormattedSource(full_citation="X. (2023). T. V. url")],
        )
        assert "IA" in report.tesis

    def test_missing_required_field(self):
        with pytest.raises(ValidationError):
            DebateReport(tesis="X")  # Missing evidencia, postura, puntos_debiles, fuentes


class TestDecomposition:
    def test_creation(self):
        d = Decomposition(
            normalized_question="¿Qué efectos tiene el ayuno?",
            subquestions=["¿Cómo afecta al metabolismo?", "¿Qué dice la evidencia clínica?"],
            queries_en=["effects of fasting on metabolism", "clinical evidence fasting"],
        )
        assert len(d.subquestions) == 2
        assert len(d.queries_en) == 2

    def test_empty_lists_valid(self):
        d = Decomposition(normalized_question="Pregunta", subquestions=[], queries_en=[])
        assert d.subquestions == []
