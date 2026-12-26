"""Apify Actor: axe-core accessibility checker.

Loads a web page in headless Chrome, runs the axe-core accessibility
engine, and stores a structured report in the default dataset.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone

from apify import Actor
from axe_selenium_python import Axe
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

PAGE_LOAD_TIMEOUT_SECS = 60
SCRIPT_TIMEOUT_SECS = 60
DEFAULT_URL = "https://www.eett.gr"
CHROMEDRIVER_PATH = "/usr/bin/chromedriver"


def create_driver() -> webdriver.Chrome:
    """Create a headless Chrome driver with sensible timeouts.

    Uses the ChromeDriver installed by the Dockerfile when present,
    otherwise falls back to Selenium Manager (local development).
    """
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")

    if os.path.exists(CHROMEDRIVER_PATH):
        service = Service(executable_path=CHROMEDRIVER_PATH)
    else:
        # Selenium Manager downloads a matching driver automatically.
        service = Service()

    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.set_page_load_timeout(PAGE_LOAD_TIMEOUT_SECS)
    driver.set_script_timeout(SCRIPT_TIMEOUT_SECS)
    return driver


def normalize_url(url: str) -> str:
    """Ensure the URL has a scheme so driver.get() does not fail."""
    url = (url or "").strip()
    if url and not url.startswith(("http://", "https://")):
        url = f"https://{url}"
    return url or DEFAULT_URL


def summarize_violations(violations: list) -> list:
    """Keep the useful fields of each violation, drop verbose check data."""
    return [
        {
            "id": violation.get("id"),
            "impact": violation.get("impact"),
            "description": violation.get("description"),
            "help": violation.get("help"),
            "helpUrl": violation.get("helpUrl"),
            "tags": violation.get("tags", []),
            "nodes": [
                {
                    "target": node.get("target"),
                    "html": node.get("html"),
                    "failureSummary": node.get("failureSummary"),
                }
                for node in violation.get("nodes", [])
            ],
        }
        for violation in violations
    ]


async def main() -> None:
    """Define the main entry point for the Apify Actor."""
    async with Actor:
        actor_input = await Actor.get_input() or {}
        url = normalize_url(actor_input.get("url"))

        driver = None
        try:
            driver = create_driver()
            driver.get(url)

            axe = Axe(driver)
            axe.inject()
            results = axe.run()

            violations = summarize_violations(results.get("violations", []))
            report = {
                "url": url,
                "testedAt": datetime.now(timezone.utc).isoformat(),
                "status": "SUCCEEDED",
                "violationsCount": len(violations),
                "passesCount": len(results.get("passes", [])),
                "incompleteCount": len(results.get("incomplete", [])),
                "violations": violations,
            }
        except Exception as exc:
            # Fail gracefully: store the error in the dataset so the run
            # still returns a result instead of hanging or crashing.
            Actor.log.exception(f"Accessibility scan failed for {url}")
            error_message = f"{type(exc).__name__}: {exc}"
            report = {
                "url": url,
                "testedAt": datetime.now(timezone.utc).isoformat(),
                "status": "FAILED",
                "error": error_message[:500],
                "violationsCount": 0,
                "passesCount": 0,
                "incompleteCount": 0,
                "violations": [],
            }
        finally:
            if driver is not None:
                driver.quit()

        await Actor.push_data(report)
