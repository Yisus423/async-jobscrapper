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
