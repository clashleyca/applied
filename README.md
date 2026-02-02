# applied

A CLI tool to track your job applications. Scrapes job postings, summarizes them with local AI, and stores everything in a local SQLite database.

## Features

- **Add applications** from URLs or manually with employer/title
- **Auto-extract** job details using Ollama (local LLM)
- **Store resumes and cover letters** with each application (compressed)
- **Track status** through the application lifecycle
- **Philosophical quotes** to keep you motivated (optional)

## Runs Locally (No GPU Required)

Applied runs locally on a standard laptop or desktop.
It was developed and tested on a 2021 MacBook Pro (M1, 16GB RAM) and does not require a GPU.

## Your Data Stays on Your Machine

All application data, resumes, and cover letters are stored locally in `~/.applied/`.
Nothing is sent to external servers. Your job search is your business.

## Requirements

- Python 3.9+
- [Ollama](https://ollama.ai) (optional, for job summarization)

## Installation

```bash
pip install applied
```

Or install from source:

```bash
git clone https://github.com/yourusername/applied.git
cd applied
pip install -e .
```

### Setting up Ollama (optional)

For automatic job posting analysis, install Ollama and pull a model:

```bash
# Install Ollama from https://ollama.ai
ollama pull llama3.2
```

## Usage

### Add an application

From a job posting URL (fetches and analyzes the page):

```bash
applied add https://company.com/jobs/123
```

Manually with details:

```bash
applied add --employer "Acme Inc" --title "Software Engineer"
```

With resume and cover letter:

```bash
applied add https://company.com/jobs/123 \
  --resume ~/Documents/resume.pdf \
  --cover ~/Documents/cover_letter.pdf
```

### List applications

```bash
applied list
```

```
┏━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ ID ┃ Date       ┃ Employer             ┃ Title                ┃ Status       ┃ Resume          ┃ Cover           ┃
┡━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ 1  │ 2024-01-15 │ Acme Corp            │ Dynamite Tester      │ interviewing │ resume.pdf      │ cover.pdf       │
│ 2  │ 2024-01-14 │ Umbrella Corporation │ Security Consultant  │ applied      │ resume_v2.pdf   │ -               │
│ 3  │ 2024-01-10 │ Initech              │ TPS Report Analyst   │ rejected     │ -               │ -               │
│ 4  │ 2024-01-08 │ Stark Industries     │ Rocket Engineer      │ offer        │ resume.pdf      │ stark_cover.pdf │
└────┴────────────┴──────────────────────┴──────────────────────┴──────────────┴─────────────────┴─────────────────┘
```

### View details

```bash
applied show 1
applied show 1 --verbose  # includes job posting preview
```

### Update status

```bash
applied status 1 interviewing
applied status 1 offer
applied status 1 rejected
```

Valid statuses: `applied`, `interviewing`, `rejected`, `offer`

### Update application details

```bash
applied update 1 --employer "New Name"
applied update 1 --title "Senior Engineer"
applied update 1 --resume ~/new_resume.pdf
applied update 1 --date 2024-01-15
```

### Export stored files

```bash
applied export 1 --resume ./my_resume.pdf
applied export 1 --cover ./cover_letter.pdf
```

### Delete an application

```bash
applied delete 1
applied delete 1 --yes  # skip confirmation
```

### Configuration

Disable motivational quotes:

```bash
applied config quotes off
```

## Data Storage

All data is stored locally in `~/.applied/`:

- `applications.db` - SQLite database
- `files/` - Compressed resumes and cover letters
- `config.json` - Configuration

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=applied
```

## License

MIT
