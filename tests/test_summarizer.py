"""Tests for summarizer module."""

import pytest

from applied.summarizer import JobSummary, _parse_response


class TestParseResponse:
    def test_parses_complete_response(self):
        response = """EMPLOYER: Acme Corporation
TITLE: Senior Software Engineer
SUMMARY: A great role working on distributed systems."""

        result = _parse_response(response)

        assert result.employer == "Acme Corporation"
        assert result.title == "Senior Software Engineer"
        assert result.summary == "A great role working on distributed systems."

    def test_handles_missing_fields(self):
        response = """EMPLOYER: Acme Corporation
TITLE: Engineer"""

        result = _parse_response(response)

        assert result.employer == "Acme Corporation"
        assert result.title == "Engineer"
        assert result.summary is None

    def test_ignores_unknown_values(self):
        response = """EMPLOYER: Unknown
TITLE: N/A
SUMMARY: A real summary here."""

        result = _parse_response(response)

        assert result.employer is None
        assert result.title is None
        assert result.summary == "A real summary here."

    def test_handles_extra_whitespace(self):
        response = """EMPLOYER:   Acme Corporation
TITLE:  Engineer
SUMMARY:   A summary.  """

        result = _parse_response(response)

        assert result.employer == "Acme Corporation"
        assert result.title == "Engineer"
        assert result.summary == "A summary."

    def test_handles_empty_response(self):
        result = _parse_response("")

        assert result.employer is None
        assert result.title is None
        assert result.summary is None

    def test_handles_malformed_response(self):
        response = "This is not the expected format at all."

        result = _parse_response(response)

        assert result.employer is None
        assert result.title is None
        assert result.summary is None

    def test_case_insensitive_unknown_values(self):
        response = """EMPLOYER: UNKNOWN
TITLE: not specified
SUMMARY: Real summary."""

        result = _parse_response(response)

        assert result.employer is None
        assert result.title is None
        assert result.summary == "Real summary."
