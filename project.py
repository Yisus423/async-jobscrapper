from dataclasses import dataclass
from abc import ABC, abstractmethod
import httpx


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


class JobSource(ABC):
    """Contract for scraping a remote job board."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Short identifier, e.g. 'remoteok' or 'remotive'."""
        ...

    @abstractmethod
    async def search(
        self,
        client: httpx.AsyncClient,
        query: str,
        **kwargs,
    ) -> list[JobPosting]:
        """Fetch job listings matching the query from this source."""
        ...


class RemoteOKSource(JobSource):
    API_URL = "https://remoteok.com/api"

    @property
    def name(self) -> str:
        return "remoteok"

    async def search(
        self,
        client: httpx.AsyncClient,
        query: str,
        **kwargs,
    ) -> list[JobPosting]:
        """Fetch jobs from RemoteOK and filter by query locally."""
        # Fetch raw data
        response = await client.get(self.API_URL, timeout=15.0)
        response.raise_for_status()  # caller handles errors via gather(return_exceptions=True)

        data = response.json()  # Response is a list: [0]=legal notice, [1..n]=job
        jobs = [self._parse_job(item) for item in data[1:]]
        jobs = [j for j in jobs if j is not None]

        # Local filter — RemoteOK API doesn't support ?query=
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

    def _parse_job(self, raw: dict) -> JobPosting | None:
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
            source=self.name,
            url=url,
            description=raw.get("description"),
            salary_min=salary_min,
            salary_max=salary_max,
            posted_date=raw.get("date"),
            tags=tuple(raw.get("tags", [])),
        )
