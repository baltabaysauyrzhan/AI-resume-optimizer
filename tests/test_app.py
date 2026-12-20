"""Unit tests for resume parsing, AI response validation, and report output."""

import io
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from streamlit.testing.v1 import AppTest

from ai_engine import analyze_resume_match
from app import (
    _get_application_verdict,
    _get_requirement_coverage,
    _make_report,
)
from parser import extract_resume_text


class UploadedText(io.BytesIO):
    """Provide the filename attribute expected from a Streamlit upload."""

    name = "resume.txt"


def test_extract_resume_text_from_valid_upload():
    upload = UploadedText(b"Python developer with API experience.")

    assert extract_resume_text(upload) == "Python developer with API experience."


def test_extract_resume_text_rejects_empty_upload():
    with pytest.raises(ValueError, match="empty"):
        extract_resume_text(UploadedText(b""))


def test_analyze_resume_match_validates_structured_response(monkeypatch):
    expected = {
        "match_score": 84,
        "summary": "The resume aligns well with this role.",
        "missing_skills": ["Kubernetes"],
        "strengths": ["Python development"],
        "resume_improvements": ["Add a measurable result to the API project."],
        "rewritten_summary": (
            "Python developer with API experience. Delivered reliable services "
            "and collaborated across teams. Brings a focus on maintainable code "
            "and measurable product impact."
        ),
        "rewritten_bullets": [
            "Built Python APIs that supported reliable service delivery.",
            "Improved API project outcomes through maintainable implementation.",
        ],
    }
    client = Mock()
    client.models.generate_content.return_value = SimpleNamespace(
        text=json.dumps(expected)
    )
    monkeypatch.setenv("GEMINI_API_KEY", "unit-test-key")
    monkeypatch.setattr("google.genai.Client", lambda **kwargs: client)

    result = analyze_resume_match(
        "Python developer", "Seeking Python engineer"
    )

    assert result == expected
    assert 0 <= result["match_score"] <= 100
    assert isinstance(result["strengths"], list)
    assert isinstance(result["missing_skills"], list)
    assert isinstance(result["resume_improvements"], list)
    assert isinstance(result["rewritten_summary"], str)
    assert isinstance(result["rewritten_bullets"], list)
    client.models.generate_content.assert_called_once()


def test_analyze_resume_match_defaults_missing_rewrite_fields(monkeypatch):
    legacy_result = {
        "match_score": 80,
        "summary": "The resume aligns with the role.",
        "missing_skills": [],
        "strengths": ["Python"],
        "resume_improvements": [],
    }
    client = Mock()
    client.models.generate_content.return_value = SimpleNamespace(
        text=json.dumps(legacy_result)
    )
    monkeypatch.setenv("GEMINI_API_KEY", "unit-test-key")
    monkeypatch.setattr("google.genai.Client", lambda **kwargs: client)

    result = analyze_resume_match("Python developer", "Seeking Python engineer")

    assert result["rewritten_summary"] == (
        "A tailored professional summary was not provided."
    )
    assert result["rewritten_bullets"] == []


def test_analyze_resume_match_rejects_out_of_range_score(monkeypatch):
    invalid_result = {
        "match_score": 101,
        "summary": "Assessment.",
        "missing_skills": [],
        "strengths": [],
        "resume_improvements": [],
    }
    client = Mock()
    client.models.generate_content.return_value = SimpleNamespace(
        text=json.dumps(invalid_result)
    )
    monkeypatch.setenv("GEMINI_API_KEY", "unit-test-key")
    monkeypatch.setattr("google.genai.Client", lambda **kwargs: client)

    with pytest.raises(RuntimeError, match="integer from 0 to 100"):
        analyze_resume_match("Python developer", "Seeking Python engineer")


def test_make_report_returns_formatted_markdown():
    report = _make_report(
        {
            "match_score": 84,
            "summary": "The resume aligns well with this role.",
            "strengths": ["Python development"],
            "missing_skills": ["Kubernetes"],
            "resume_improvements": ["Add a measurable result to the API project."],
        }
    )

    assert report.strip()
    assert "# AI Resume Match Report" in report
    assert "## Match Score: 84%" in report
    assert "## Key Requirements Coverage" in report
    assert "Covered: 1/2 key requirements" in report
    assert report.count("- Python development") == 1
    assert report.count("- Kubernetes") == 1
    assert "- Python development" in report
    assert "- Kubernetes" in report
    assert "- Add a measurable result to the API project." in report
    assert "Tailored Resume Rewrite" not in report
    assert "Python developer with API experience." not in report
    assert "Built Python APIs" not in report


def test_make_report_handles_legacy_results_without_rewrites():
    report = _make_report(
        {
            "match_score": 84,
            "summary": "The resume aligns well with this role.",
            "strengths": [],
            "missing_skills": [],
            "resume_improvements": [],
        }
    )

    assert "## Match Score: 84%" in report
    assert "## Summary" in report
    assert "## Strengths" in report
    assert "## Missing or Weak Skills" in report
    assert "## Resume Improvements" in report
    assert "Tailored Resume Rewrite" not in report


def test_requirement_coverage_deduplicates_and_prioritizes_missing_items():
    coverage = _get_requirement_coverage(
        {
            "strengths": ["Python", "1C", "Python", " Leasing experience "],
            "missing_skills": ["python", "B2", "B4", "B2"],
        }
    )

    assert coverage == {
        "covered": ["1C", "Leasing experience"],
        "missing": ["python", "B2", "B4"],
    }


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (80, "Verdict: Strong fit — ready to apply after a quick proofread."),
        (60, "Verdict: Good potential — tailor the highlighted gaps before applying."),
        (59, "Verdict: Not ready to apply as-is — close the key gaps first or target a closer role."),
    ],
)
def test_application_verdict_matches_score(score, expected):
    _, verdict = _get_application_verdict(score)

    assert verdict == expected


def test_analyzer_hides_rewrite_fields_from_results_ui():
    app = AppTest.from_file(Path(__file__).parents[1] / "app.py")
    app.session_state["screen"] = "Analyzer"
    app.session_state["analysis_result"] = {
        "match_score": 84,
        "summary": "The resume aligns well with this role.",
        "strengths": ["Python development"],
        "missing_skills": ["Kubernetes"],
        "resume_improvements": ["Add a measurable result to the API project."],
        "rewritten_summary": "This field should be ignored by the UI.",
        "rewritten_bullets": ["This bullet should be ignored by the UI."],
    }
    app.session_state["resume_text"] = "Python developer"
    app.run()

    assert not app.exception
    assert "Tailored Resume Rewrite" not in {
        item.value for item in app.subheader
    }
    assert "Key Requirements Coverage" in {
        item.value for item in app.subheader
    }
    assert {
        "Summary",
        "Strengths",
        "Missing or weak skills",
        "Resume improvements",
    }.issubset({item.value for item in app.subheader})
    rendered = "\n".join(
        item.value
        for group in (app.success, app.info, app.warning)
        for item in group
    )
    assert "Verdict: Strong fit" in rendered
    assert any(metric.label == "Requirements Covered" and metric.value == "1/2" for metric in app.metric)
    assert len(app.progress) == 1
    markdown_values = [item.value for item in app.markdown]
    assert markdown_values.count("- Python development") == 1
    assert markdown_values.count("- Kubernetes") == 1
