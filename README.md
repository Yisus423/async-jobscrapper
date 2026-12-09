# Async Job Scrapper

#### Video Demo: https://youtube.com/shorts/LOSZnNp-Gy0?si=KF1bJCrmvIfUZS1C

## Description:
This project is a Command-Line Interface (CLI) tool built in Python that fetches and filters remote job listings from the RemoteOK API. The main goal was to create a fast, asynchronous, and visually appealing tool for developers to search for jobs without leaving their terminal.

### File Structure and Design Choices:
The core logic of the project is contained in `project.py`. Instead of using Object-Oriented Programming (OOP), I decided to use a strictly functional design approach. I separated the network logic (I/O) from the data parsing logic (business rules) using pure functions. For example, `search()` only handles the HTTP request, while `parse_job()` and `parse_jobs()` handle the data transformation. This separation makes the code highly modular and, most importantly, easily testable.

I chose `httpx` over the standard `requests` library because it supports asynchronous programming (`async`/`await`). This means the program can fetch data from the API without blocking the terminal execution. When a user searches for a job, a loading spinner runs in the background while the async request is in progress, providing a much better user experience.

For the user interface, I used the `rich` library. Instead of plain text, the results are rendered in a beautifully formatted table with colors and borders. I also implemented hyperlinks (OSC 8) so users can click on a job URL directly from the terminal and open it in their browser, bridging the gap between the terminal and the web.

### Functionality:
The user is prompted to enter a search query (or leave it blank to see all jobs). The script fetches the data, filters the jobs locally (since RemoteOK does not support server-side querying via URL), and displays the results. If the user selects a job by typing its ID, the program prints the clickable URL and a brief description. 

### Scope and Design Evolution
Initially, my idea was to build a multi-provider job scraper that fetched data from multiple platforms like LinkedIn and Indeed. However, I quickly realized that scraping those sites directly is brittle, prone to breaking, and often violates their Terms of Service. I decided to pivot and use a reliable public API (RemoteOK) instead. This allowed me to focus my energy on what really mattered: building a solid asynchronous architecture, isolating the logic with pure functions, and creating a beautiful terminal output. This pivot taught me a valuable lesson in scope management: it is better to build a smaller, highly polished, and maintainable tool than a massive, fragile one.

### Testing (`test_project.py`):
The project includes a robust test suite. Using `pytest`, I wrote unit tests for the pure functions: `parse_job` ensures it correctly parses raw JSON and handles missing data (like null salaries), `filter_jobs` verifies the local search logic, and `format_salary` checks the string formatting for salary ranges. Because the business logic is isolated from the network, these tests run instantly and without needing an internet connection or mocking the API.

This project helped me understand the complexities of asynchronous Python, the importance of separating concerns (I/O vs. logic), and how to build interactive and beautiful CLIs using modern Python libraries.
