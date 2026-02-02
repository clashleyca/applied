"""Ollama-based job posting summarization."""

from dataclasses import dataclass
from typing import Optional

import ollama


@dataclass
class JobSummary:
    """Extracted job information."""
    employer: Optional[str] = None
    title: Optional[str] = None
    summary: Optional[str] = None


def summarize_job(job_text: str, model: str = "llama3.2") -> JobSummary:
    """
    Use Ollama to extract employer, title, and summary from job text.

    Returns a JobSummary with extracted fields (may be None if extraction fails).
    """
    prompt = f"""Analyze this job posting and extract the following information.
Respond in exactly this format with no other text:
EMPLOYER: <company name>
TITLE: <job title>
SUMMARY: <2-3 sentence summary of the role and key requirements>

Job posting:
{job_text[:8000]}"""  # Limit text length for context window

    try:
        response = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
        )

        return _parse_response(response["message"]["content"])

    except Exception:
        # Ollama unavailable or error - return empty summary
        return JobSummary()


def get_philosophical_quote(model: str = "llama3.2") -> str:
    """
    Get an encouraging quote from a 'famous philosopher' with max temperature.

    Who knows what wisdom (or nonsense) will emerge.
    """
    import random

    prompts = [
        'Give an encouraging quote from a philosopher. Avoid well-known or commonly quoted sayings. Name the philosopher. One line only. Limit to 20 words. Format: "<quote>" - <author>',
    ]

    prompt = random.choice(prompts)

    try:
        response = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 2.0},  # max hallucinations
        )
        quote = response["message"]["content"].strip()
        # Collapse any newlines/extra whitespace into single spaces
        return " ".join(quote.split())
    except Exception:
        return ""


def _parse_response(response_text: str) -> JobSummary:
    """Parse the structured response from Ollama."""
    result = JobSummary()

    for line in response_text.split("\n"):
        line = line.strip()

        if line.startswith("EMPLOYER:"):
            value = line[9:].strip()
            if value and value.lower() not in ("unknown", "n/a", "not specified"):
                result.employer = value

        elif line.startswith("TITLE:"):
            value = line[6:].strip()
            if value and value.lower() not in ("unknown", "n/a", "not specified"):
                result.title = value

        elif line.startswith("SUMMARY:"):
            value = line[8:].strip()
            if value:
                result.summary = value

    return result
