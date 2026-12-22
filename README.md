# Daily Digest & Automation Toolkit

A collection of dependency-free Python 3.10+ utilities and documentation:

1. **Automated Daily Digest (`daily_digest/`)**: Fetches top news headlines, current weather, and a motivational quote, renders a clean HTML email, and sends it via `smtplib` (supports `--dry-run` HTML preview).
2. **CSV Summary Report (`scripts/csv_summary.py`)**: Reads any CSV file and generates a Markdown/text statistical summary report (includes `data/sample_sales.csv`).
3. **Public API Demo (`scripts/public_api_demo.py`)**: Makes 3 public API calls (Weather, News, Jokes) and parses the JSON responses.
4. **File Organiser (`scripts/file_organiser.py`)**: Sorts files into folders by extension or category with collision handling and `--dry-run` support.
5. **Prompt Engineering Cheat Sheet (`docs/prompt_engineering_cheat_sheet.md`)**: 10 optimised prompts for common engineering, data, and communication tasks.

## Setup

All scripts use the Python standard library (`urllib.request`, `json`, `csv`, `smtplib`, `email`, `pathlib`, `shutil`, `argparse`). No third-party `pip install` is required.

For the Daily Digest emailer, copy `.env.example` to `.env` (or export the environment variables) and fill in your SMTP credentials:

```bash
cp .env.example .env
```

## Usage

### 1. Automated Daily Digest
Preview the HTML email locally without sending:
```bash
python -m daily_digest.main --city "London" --lat 51.5072 --lon -0.1276 --dry-run
```
Send the email via SMTP:
```bash
python -m daily_digest.main --city "London" --lat 51.5072 --lon -0.1276
```

### 2. CSV Summary Report
```bash
python scripts/csv_summary.py data/sample_sales.csv --output output/sales_report.md
```

### 3. Public API Demo (3 Calls)
```bash
python scripts/public_api_demo.py
```

### 4. File Organiser
Preview changes first with `--dry-run`:
```bash
python scripts/file_organiser.py /path/to/messy_folder --dry-run
python scripts/file_organiser.py /path/to/messy_folder
```
