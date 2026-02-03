"""Job page scraping and text extraction."""

import re
from dataclasses import dataclass
from urllib.parse import parse_qs, urlparse

import requests
from bs4 import BeautifulSoup


@dataclass
class ScrapedJob:
    """Scraped job information."""
    raw_content: str
    employer: str | None = None
    title: str | None = None


def _extract_employer_from_url(url: str) -> str | None:
    """Extract employer name from URL patterns."""
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    path = parsed.path

    # job-boards.greenhouse.io/{company}/jobs/{id}
    if "job-boards.greenhouse.io" in host:
        parts = path.strip("/").split("/")
        if parts:
            return _normalize_employer(parts[0])

    # jobs.ashbyhq.com/{company}/{id}
    if "ashbyhq.com" in host:
        parts = path.strip("/").split("/")
        if parts:
            return _normalize_employer(parts[0])

    # {company}.com/...?gh_jid= or ?ashby_jid= (embedded job boards)
    params = parse_qs(parsed.query)
    if "gh_jid" in params or "ashby_jid" in params:
        return _extract_company_from_domain(host)

    # careers.{company}.com or jobs.{company}.com
    if host.startswith("careers.") or host.startswith("jobs."):
        parts = host.split(".")
        if len(parts) >= 2:
            return _normalize_employer(parts[1])

    return None


def _extract_company_from_domain(host: str) -> str | None:
    """Extract company name from domain like www.samsara.com -> samsara."""
    # Remove www. prefix
    if host.startswith("www."):
        host = host[4:]

    # Get first part of domain
    parts = host.split(".")
    if parts:
        return _normalize_employer(parts[0])
    return None


def _normalize_employer(name: str) -> str:
    """Normalize employer name: capitalize, handle dashes."""
    # Replace dashes/underscores with spaces and title case
    name = name.replace("-", " ").replace("_", " ")
    return name.title()


def _extract_ashby_info(url: str) -> tuple[str, str] | None:
    """Extract company and job ID from Ashby URL."""
    parsed = urlparse(url)

    # Direct Ashby URL: jobs.ashbyhq.com/{company}/{job_id}
    if "ashbyhq.com" in parsed.netloc:
        parts = parsed.path.strip("/").split("/")
        if len(parts) >= 2:
            return parts[0], parts[1]

    # Embedded Ashby: {domain}/?ashby_jid={id}
    params = parse_qs(parsed.query)
    if "ashby_jid" in params:
        return None, params["ashby_jid"][0]

    return None


def _fetch_ashby_job(company: str | None, job_id: str, timeout: int = 30) -> ScrapedJob | None:
    """Fetch job content from Ashby job board page."""
    if company:
        url = f"https://jobs.ashbyhq.com/{company}/{job_id}"
    else:
        # For embedded Ashby, we need to use the API
        url = f"https://jobs.ashbyhq.com/api/non-user-graphql?op=ApiJobPosting"

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    try:
        if company:
            response = requests.get(url, headers=headers, timeout=timeout)
            if response.status_code != 200:
                return None

            soup = BeautifulSoup(response.content, "html.parser")
            parts = []
            employer = None
            title = None

            # Extract from title tag: "Job Title @ Company"
            title_tag = soup.find("title")
            if title_tag and "@" in title_tag.text:
                title_text = title_tag.text.strip()
                job_title, emp = title_text.rsplit("@", 1)
                employer = emp.strip()
                title = job_title.strip()

            # Extract description from meta tag
            meta_desc = soup.find("meta", {"name": "description"})
            if meta_desc and meta_desc.get("content"):
                parts.append(meta_desc["content"])

            if parts or title:
                return ScrapedJob(
                    raw_content="\n".join(parts) if parts else "",
                    employer=employer,
                    title=title,
                )

    except Exception:
        pass

    return None


def _extract_greenhouse_id(url: str) -> str | None:
    """Extract Greenhouse job ID from URL."""
    # Check for gh_jid parameter
    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    if "gh_jid" in params:
        return params["gh_jid"][0]

    # Check for /jobs/NNNN pattern in greenhouse URLs
    match = re.search(r"/jobs/(\d+)", url)
    if match:
        return match.group(1)

    return None


def _extract_greenhouse_company(url: str) -> str | None:
    """Extract company from Greenhouse URL."""
    parsed = urlparse(url)

    # job-boards.greenhouse.io/{company}/jobs/{id}
    if "job-boards.greenhouse.io" in parsed.netloc:
        parts = parsed.path.strip("/").split("/")
        if parts:
            return _normalize_employer(parts[0])

    # boards.greenhouse.io/{company}/jobs/{id}
    if "boards.greenhouse.io" in parsed.netloc:
        parts = parsed.path.strip("/").split("/")
        if parts and parts[0] != "embed":
            return _normalize_employer(parts[0])

    return None


def _fetch_greenhouse_job(job_id: str, url: str, timeout: int = 30) -> ScrapedJob | None:
    """Fetch job content from Greenhouse job board."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    # Try to get employer from URL first
    employer = _extract_greenhouse_company(url) or _extract_employer_from_url(url)

    try:
        # Try fetching from greenhouse API
        api_url = f"https://boards-api.greenhouse.io/v1/boards/embed/jobs/{job_id}"
        response = requests.get(api_url, headers=headers, timeout=timeout)
        if response.status_code == 200:
            data = response.json()
            parts = []
            title = data.get("title")

            if data.get("location", {}).get("name"):
                parts.append(f"Location: {data['location']['name']}")
            if data.get("content"):
                soup = BeautifulSoup(data["content"], "html.parser")
                parts.append(soup.get_text(separator="\n", strip=True))

            if parts or title:
                return ScrapedJob(
                    raw_content="\n".join(parts) if parts else "",
                    employer=employer,
                    title=title,
                )
    except Exception:
        pass

    # Fallback to embed page
    try:
        embed_url = f"https://boards.greenhouse.io/embed/job_app?for=&token={job_id}"
        response = requests.get(embed_url, headers=headers, timeout=timeout)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, "html.parser")

        # Remove script and style
        for element in soup(["script", "style"]):
            element.decompose()

        text = soup.get_text(separator="\n", strip=True)
        lines = [line.strip() for line in text.split("\n") if line.strip()]

        return ScrapedJob(
            raw_content="\n".join(lines),
            employer=employer,
            title=None,
        )
    except Exception:
        return None


def fetch_job_page(url: str, timeout: int = 30) -> ScrapedJob:
    """
    Fetch a job posting URL and extract the text content.

    Returns a ScrapedJob with extracted employer, title, and raw content.
    """
    # Extract employer from URL first (works for all supported patterns)
    url_employer = _extract_employer_from_url(url)

    # Try Ashby first
    ashby_info = _extract_ashby_info(url)
    if ashby_info:
        result = _fetch_ashby_job(ashby_info[0], ashby_info[1], timeout)
        if result:
            # Prefer scraped employer, fall back to URL-extracted
            if not result.employer:
                result.employer = url_employer
            return result

    # Try Greenhouse
    gh_id = _extract_greenhouse_id(url)
    if gh_id:
        result = _fetch_greenhouse_job(gh_id, url, timeout)
        if result:
            if not result.employer:
                result.employer = url_employer
            return result

    # Generic scraping
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "html.parser")

    # Try to extract title from page
    title = None
    title_tag = soup.find("title")
    if title_tag:
        title_text = title_tag.text.strip()
        # Common patterns: "Job Title | Company" or "Job Title - Company" or "Job Title @ Company"
        for sep in [" | ", " - ", " @ ", " – "]:
            if sep in title_text:
                title = title_text.split(sep)[0].strip()
                break

    # Remove script and style elements
    for element in soup(["script", "style", "nav", "header", "footer", "aside"]):
        element.decompose()

    # Try to find main content areas common in job postings
    main_content = None

    # Look for common job posting containers
    selectors = [
        "article",
        "[class*='job-description']",
        "[class*='jobDescription']",
        "[class*='job-details']",
        "[class*='jobDetails']",
        "[id*='job-description']",
        "[id*='jobDescription']",
        "main",
        "[role='main']",
    ]

    for selector in selectors:
        found = soup.select_one(selector)
        if found:
            main_content = found
            break

    # Fall back to body if no specific container found
    if main_content is None:
        main_content = soup.body or soup

    # Extract text
    text = main_content.get_text(separator="\n", strip=True)

    # Clean up excessive whitespace
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    raw_content = "\n".join(lines)

    return ScrapedJob(
        raw_content=raw_content,
        employer=url_employer,
        title=title,
    )
