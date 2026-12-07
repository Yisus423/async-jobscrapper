# Async Job Scraper

A CLI tool built in Python to fetch and filter remote job listings from the RemoteOK API.

## Features
- Asynchronous HTTP requests using `httpx`.
- Rich terminal UI with `rich` tables and prompts.
- Local filtering by title, company, or tags.
- Fully tested with `pytest`.

## Installation
This project uses `uv` for dependency management.
```bash
# clone the repo 
git clone https://github.com/Yisus423/async-jobscrapper.git
cd async-jobscrapper

uv sync

# or if you don't use uv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requeriments.txt
```
## Usage
Run the scraper and follow the prompt:
```bash
uv run project.py
# if you don't use uvv
python3 project.py 
```
## Testing
Run the test suite:
```bash
uv run pytest
# please install uv for i don't write "if you don't use uv"anymore:
pytest
```
