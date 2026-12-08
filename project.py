from dataclasses import dataclass

import httpx
from rich import box
from rich.console import Console
from rich.prompt import Prompt, IntPrompt
from rich.table import Table


async def main():
    console = Console()
    query = Prompt.ask(
        "[bold #e6b450]Search for a job[/] [bold cyan](leave blank to show all)[/]",
        console=console,
    )
    with console.status("[bold green]Fetching jobs...", spinner="earth"):
        async with httpx.AsyncClient() as client:
            res = await search(client, api_url="https://remoteok.com/api")
            jobs = parse_jobs(res)
    jobs = filter_jobs(jobs, query)
    if not jobs:
        console.print("[bold red]No jobs found for that query.[/]")
        return

    render_jobs(jobs, console)
    valid_ids = [str(i) for i in range(1, len(jobs) + 1)] + ["0"]
    id = IntPrompt.ask(
        "[bold #e6b450]Enter a job Id to see the link[/] [bold cyan](or 0 to exit)[/]",
        choices=valid_ids,
        show_choices=False,
        show_default=False,
        default="0",
        console=console,
    )
    if id == "0":
        console.print("[dim]Goodbye![/]")
        return
    selected_job = jobs[id - 1]
    console.print(
        f"[bold #e6b450]URL:[/][link={selected_job.url}]{selected_job.url}[/link]"
    )


@dataclass(frozen=True)
class JobPosting:
    """A job listing scraped from a remote job board.

    Immutable by design (frozen=True) so instances can be hashed,
    stored in sets for deduplication, and safely shared across async tasks.
    """

    title: str
    company: str
    location: str
    source: str
    url: str
    description: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    salary_raw: str | None = None
    posted_date: str | None = None
    tags: tuple[str, ...] = ()
    job_type: str | None = None
    category: str | None = None


async def search(client: httpx.AsyncClient, api_url: str) -> list[dict]:
    response = await client.get(url=api_url, timeout=15.0)
    response.raise_for_status()
    return response.json()


def parse_job(raw: dict) -> JobPosting | None:
    """Convert a raw RemoteOK job dict into a JobPosting. Skip if critical fields are missing."""

    title = raw.get("position", "").strip()
    url = raw.get("apply_url", "").strip()

    # Skip malformed entries: no title or no URL
    if not title or not url:
        return None

    # RemoteOK returns 0 when salary is not specified
    salary_min = raw.get("salary_min") or None
    salary_max = raw.get("salary_max") or None

    return JobPosting(
        title=title,
        company=raw.get("company", ""),
        location=raw.get("location", ""),
        source="remoteok",
        url=url,
        description=raw.get("description"),
        salary_min=salary_min,
        salary_max=salary_max,
        posted_date=raw.get("date"),
        tags=tuple(raw.get("tags", [])),
    )


def parse_jobs(data: list[dict]) -> list[JobPosting]:
    """Convert a list of RemoteOK job dicts into a JobPosting list"""

    jobs = [parse_job(item) for item in data[1:]]
    jobs = [j for j in jobs if j is not None]
    return jobs


def filter_jobs(jobs: list[JobPosting], query: str) -> list[JobPosting]:
    """Filter by query locally, RemoteOk API doesn't support ?query="""
    if query:
        query_lower = query.lower()
        jobs = [
            j
            for j in jobs
            if query_lower in j.title.lower()
            or query_lower in j.company.lower()
            or any(query_lower in tag.lower() for tag in j.tags)
        ]

    return jobs


def render_jobs(jobs: list[JobPosting], console: Console) -> None:
    """Render a list of JobPosting as a Table"""
    table = Table(
        title=f"[bold #e6b450]{len(jobs)} Jobs[/]",
        box=box.ROUNDED,
        border_style="#e6b450",
        header_style="bold cyan",
    )
    table.add_column("Id", style="dim", justify="right")
    table.add_column("Title", style="bold")
    table.add_column("Company", style="white")
    table.add_column("Location", style="dim")
    table.add_column("Salary", style="green")
    table.add_column("Tags", style="yellow")

    for idx, job in enumerate(jobs, start=1):
        table.add_row(
            str(idx),
            job.title,
            job.company or "Unknown",
            job.location or "Unknown",
            format_salary(job),
            format_tags(job),
        )
    console.print(table)


def format_salary(job: JobPosting) -> str:
    """Formats salary values into a readable string"""
    if job.salary_min and job.salary_max:
        return f"{job.salary_min}$ / {job.salary_max}$"
    elif job.salary_min:
        return f"{job.salary_min}$"
    elif job.salary_max:
        return f"{job.salary_max}$"
    elif job.salary_raw:
        return job.salary_raw
    else:
        return "Unknown"


def format_tags(job: JobPosting) -> str:
    """Joins tags into a comma-separated string"""
    return ", ".join(job.tags) if job.tags else "N/A"


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
