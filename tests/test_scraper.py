"""Tests for scraper module."""

import pytest

from applied.scraper import _extract_ashby_info, _extract_greenhouse_id


class TestExtractAshbyInfo:
    def test_extracts_company_and_job_id(self):
        url = "https://jobs.ashbyhq.com/docker/669cedbe-f86e-4d65-abaa-c6611cb0d2"

        result = _extract_ashby_info(url)

        assert result == ("docker", "669cedbe-f86e-4d65-abaa-c6611cb0d2")

    def test_handles_company_with_dashes(self):
        url = "https://jobs.ashbyhq.com/some-company/abc123"

        result = _extract_ashby_info(url)

        assert result == ("some-company", "abc123")

    def test_returns_none_for_non_ashby(self):
        url = "https://example.com/jobs/123"

        result = _extract_ashby_info(url)

        assert result is None

    def test_returns_none_for_incomplete_path(self):
        url = "https://jobs.ashbyhq.com/docker"

        result = _extract_ashby_info(url)

        assert result is None


class TestExtractGreenhouseId:
    def test_extracts_from_gh_jid_param(self):
        url = "https://company.com/jobs?gh_jid=12345"

        result = _extract_greenhouse_id(url)

        assert result == "12345"

    def test_extracts_from_jobs_path(self):
        url = "https://boards.greenhouse.io/company/jobs/12345"

        result = _extract_greenhouse_id(url)

        assert result == "12345"

    def test_returns_none_for_no_id(self):
        url = "https://example.com/careers"

        result = _extract_greenhouse_id(url)

        assert result is None
