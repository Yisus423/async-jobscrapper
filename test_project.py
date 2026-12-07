from project import JobPosting, filter_jobs, format_salary, parse_job


def test_parse_job_valid():
    raw = {"position": "Dev", "apply_url": "http://x.com", "tags": ["python"]}
    job = parse_job(raw)
    assert job is not None
    assert job.title == "Dev"


def test_parse_job_invalid():
    # Mising title
    raw = {"apply_url": "http://x.com"}
    assert parse_job(raw) is None


def test_filter_jobs():
    jobs = [
        JobPosting("Python Dev", "A", "Remote", "src", "url", tags=("python",)),
        JobPosting("React Dev", "B", "Remote", "src", "url", tags=("react",)),
    ]
    result = filter_jobs(jobs, "python")
    assert len(result) == 1
    assert result[0].title == "Python Dev"


def test_format_salary():
    job = JobPosting("A", "B", "C", "D", "E", salary_min=50000, salary_max=80000)
    assert format_salary(job) == "50000$ / 80000$"
