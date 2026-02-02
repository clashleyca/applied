"""Job page scraping and text extraction."""

import re
from urllib.parse import parse_qs, urlparse

import requests
from bs4 import BeautifulSoup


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


def _fetch_greenhouse_job(job_id: str, timeout: int = 30) -> str | None:
    """Fetch job content from Greenhouse job board."""
    # Try the job board page which has the full description
    board_url = f"https://boards.greenhouse.io/embed/job_board/js?for=&b=&job_id={job_id}"
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    try:
        # Try fetching from greenhouse API
        api_url = f"https://boards-api.greenhouse.io/v1/boards/embed/jobs/{job_id}"
        response = requests.get(api_url, headers=headers, timeout=timeout)
        if response.status_code == 200:
            data = response.json()
            parts = []
            if data.get("title"):
                parts.append(f"Title: {data['title']}")
            if data.get("location", {}).get("name"):
                parts.append(f"Location: {data['location']['name']}")
            if data.get("content"):
                soup = BeautifulSoup(data["content"], "html.parser")
                parts.append(soup.get_text(separator="\n", strip=True))
            if parts:
                return "\n".join(parts)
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
        return "\n".join(lines)
    except Exception:
        return None


def fetch_job_page(url: str, timeout: int = 30) -> str:
    """
    Fetch a job posting URL and extract the text content.

    Returns the extracted text from the page.
    """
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
    text = "\n".join(lines)

    # If content is empty or too short, try Greenhouse fallback
    if len(text) < 100:
        gh_id = _extract_greenhouse_id(url)
        if gh_id:
            gh_content = _fetch_greenhouse_job(gh_id, timeout)
            if gh_content and len(gh_content) > len(text):
                return gh_content

    return text
