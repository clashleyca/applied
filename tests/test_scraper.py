"""Tests for scraper module."""

import pytest

from applied.scraper import (
    _extract_ashby_info,
    _extract_employer_from_url,
    _extract_greenhouse_id,
)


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

    def test_extracts_embedded_ashby_jid(self):
        url = "https://chronosphere.io/careers/?ashby_jid=3e3cad7d-436a-4bcb-aa92-fa60e26d3c09"

        result = _extract_ashby_info(url)

        assert result == (None, "3e3cad7d-436a-4bcb-aa92-fa60e26d3c09")


class TestExtractEmployerFromUrl:
    def test_greenhouse_direct_url(self):
        url = "https://job-boards.greenhouse.io/figma/jobs/5691886004"

        result = _extract_employer_from_url(url)

        assert result == "Figma"

    def test_greenhouse_embedded_url(self):
        url = "https://www.samsara.com/company/careers/roles/7356410?gh_jid=7356410"

        result = _extract_employer_from_url(url)

        assert result == "Samsara"

    def test_ashby_direct_url(self):
        url = "https://jobs.ashbyhq.com/docker/669cedbe-f86e-4d65-abaa-c6611cb0d2ff"

        result = _extract_employer_from_url(url)

        assert result == "Docker"

    def test_ashby_embedded_url(self):
        url = "https://chronosphere.io/careers/?ashby_jid=3e3cad7d-436a-4bcb-aa92-fa60e26d3c09"

        result = _extract_employer_from_url(url)

        assert result == "Chronosphere"

    def test_careers_subdomain(self):
        url = "https://careers.cisco.com/global/en/job/2004239"

        result = _extract_employer_from_url(url)

        assert result == "Cisco"

    def test_normalizes_dashes_to_spaces(self):
        url = "https://job-boards.greenhouse.io/some-cool-company/jobs/123"

        result = _extract_employer_from_url(url)

        assert result == "Some Cool Company"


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
