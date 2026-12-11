"""Local Selenium scrapers adapted from selenium_only_project.ipynb.

Uses the CSS selectors and extraction fields from the original Colab notebook.
No BeautifulSoup is used.
"""

from __future__ import annotations

import re
import time
import shutil
from typing import Callable, Optional

import pandas as pd
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException, WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

ProgressCallback = Optional[Callable[[int, int, str], None]]

DAKAR_BASE_URL = "https://dakar-auto.com/senegal/voitures-4?&page={}"
GAARAAS_BASE_URL = "https://www.gaaraas.com/fr/users/dakar-auto?page={}"


def create_driver(headless: bool = True) -> webdriver.Chrome:
    """Create a local Chrome WebDriver. Selenium Manager resolves the driver."""
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-gpu")

    # Use a system-installed browser when available (cloud or local Linux).
    browser_path = (
        shutil.which("chromium")
        or shutil.which("chromium-browser")
        or shutil.which("google-chrome")
    )

    if browser_path:
        options.binary_location = browser_path

    # Use the system driver when available; otherwise Selenium Manager.
    driver_path = shutil.which("chromedriver")

    if driver_path:
        service = Service(executable_path=driver_path)
        return webdriver.Chrome(service=service, options=options)

    return webdriver.Chrome(options=options)


def detect_dakar_last_page(driver: webdriver.Chrome) -> int:
    """Read the last pagination link, as done in the original notebook."""
    driver.get(DAKAR_BASE_URL.format(1))
    try:
        link = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".pagination li:last-child a"))
        )
        href = link.get_attribute("href") or ""
        match = re.search(r"page=(\d+)", href)
        if match:
            return int(match.group(1))
    except TimeoutException:
        pass
    raise RuntimeError("Could not detect Dakar-Auto's last page. The pagination layout may have changed.")


def _text_or_none(element, selector: str) -> Optional[str]:
    try:
        value = element.find_element(By.CSS_SELECTOR, selector).text.strip()
        return value or None
    except NoSuchElementException:
        return None


def scrape_dakar_auto(
    start_page: int = 1,
    end_page: Optional[int] = None,
    progress_callback: ProgressCallback = None,
    headless: bool = True,
) -> pd.DataFrame:
    """Scrape Dakar-Auto listing pages using the notebook's selectors."""
    if start_page < 1:
        raise ValueError("start_page must be at least 1")

    driver = create_driver(headless=headless)
    records = []
    try:
        last_page = detect_dakar_last_page(driver) if end_page is None else end_page
        if last_page < start_page:
            raise ValueError("end_page must be greater than or equal to start_page")
        total = last_page - start_page + 1

        for count, page in enumerate(range(start_page, last_page + 1), start=1):
            driver.get(DAKAR_BASE_URL.format(page))
            try:
                WebDriverWait(driver, 12).until(
                    EC.presence_of_all_elements_located(
                        (By.CSS_SELECTOR, '[class="listings-cards__list-item mb-md-3 mb-3"]')
                    )
                )
            except TimeoutException:
                # A page with no listings can legitimately return no cards.
                pass

            containers = driver.find_elements(
                By.CSS_SELECTOR, '[class="listings-cards__list-item mb-md-3 mb-3"]'
            )
            for container in containers:
                try:
                    title = container.find_element(By.CSS_SELECTOR, "h2 a").get_attribute("title") or ""
                    title_parts = title.split()
                    if len(title_parts) < 2:
                        continue

                    condition = _text_or_none(container, ".badge-primary")
                    price = _text_or_none(container, ".listing-card__header__price")
                    if price:
                        price = price.replace("\u202f", ",").replace("F CFA", "").strip()

                    mileage = None
                    transmission = None
                    fuel = None
                    try:
                        mileage = container.find_element(By.CSS_SELECTOR, ".icon-road-perspective").find_element(
                            By.XPATH, "../.."
                        ).text.replace("km", "").strip()
                    except NoSuchElementException:
                        pass
                    try:
                        transmission = container.find_element(By.CSS_SELECTOR, ".icon-gear-icon").find_element(
                            By.XPATH, "../.."
                        ).text.strip()
                    except NoSuchElementException:
                        pass
                    try:
                        fuel = container.find_element(By.CSS_SELECTOR, ".icon-fuel").find_element(
                            By.XPATH, "../.."
                        ).text.strip()
                    except NoSuchElementException:
                        pass

                    owner = _text_or_none(container, ".time-author a")
                    if owner:
                        owner = owner.replace("Par ", "")
                    try:
                        image_url = container.find_element(
                            By.CSS_SELECTOR, ".listing-card__aside img"
                        ).get_attribute("src")
                    except NoSuchElementException:
                        image_url = None
                    category = _text_or_none(container, ".listing-card__header__category")
                    if category and condition:
                        category = category.replace(condition, "").strip()

                    records.append({
                        "brand": title_parts[0],
                        "model": " ".join(title_parts[1:-1]),
                        "model_year": title_parts[-1],
                        "condition": condition,
                        "price": price,
                        "mileage": mileage,
                        "transmission": transmission,
                        "fuel": fuel,
                        "owner": owner,
                        "image_url": image_url,
                        "category": category,
                        "source": "Dakar-Auto",
                    })
                except (NoSuchElementException, WebDriverException):
                    # Skip a malformed listing without stopping the whole page.
                    continue

            if progress_callback:
                progress_callback(count, total, f"Dakar-Auto: page {page} — {len(containers)} listings found")

        return pd.DataFrame(records)
    finally:
        driver.quit()


def scrape_gaaraas(
    start_page: int = 1,
    end_page: int = 100,
    progress_callback: ProgressCallback = None,
    headless: bool = True,
) -> pd.DataFrame:
    """Scrape Gaaraas pages using the selectors and field layout in the notebook."""
    if start_page < 1 or end_page < start_page:
        raise ValueError("Use page numbers where 1 <= start_page <= end_page")

    driver = create_driver(headless=headless)
    records = []
    try:
        total = end_page - start_page + 1
        for count, page in enumerate(range(start_page, end_page + 1), start=1):
            driver.get(GAARAAS_BASE_URL.format(page))
            try:
                WebDriverWait(driver, 12).until(
                    EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".common-ad-card"))
                )
            except TimeoutException:
                pass

            containers = driver.find_elements(By.CSS_SELECTOR, ".common-ad-card")
            for container in containers:
                try:
                    title = container.find_element(By.CSS_SELECTOR, "h4").text.split()
                    if len(title) < 2:
                        continue
                    year = title[0]
                    brand = title[1]
                    model = " ".join(title[2:])

                    price = _text_or_none(container, ".ad-vehicle-price .price")
                    if price:
                        price = price.replace(" ", "")
                    gearbox = _text_or_none(container, ".transmission span")
                    region = _text_or_none(container, ".location")
                    mileage = _text_or_none(container, ".ad-vehicle-mileage .value")
                    if mileage:
                        mileage = mileage.replace("KM", "").strip().replace(" ", "")

                    records.append({
                        "brand": brand,
                        "model": model,
                        "model_year": year,
                        "price": price,
                        "mileage": mileage,
                        "gearbox": gearbox,
                        "region": region,
                        "source": "Gaaraas",
                    })
                except (NoSuchElementException, WebDriverException):
                    continue

            if progress_callback:
                progress_callback(count, total, f"Gaaraas: page {page} — {len(containers)} listings found")

        return pd.DataFrame(records)
    finally:
        driver.quit()


def scrape_vehicles(
    source: str,
    start_page: int,
    end_page: Optional[int] = None,
    progress_callback: ProgressCallback = None,
    headless: bool = True,
) -> pd.DataFrame:
    """Convenience dispatcher for the two supported listing sources."""
    normalized = source.strip().lower()
    if normalized in {"dakar-auto", "dakar auto", "dakar"}:
        return scrape_dakar_auto(start_page, end_page, progress_callback, headless)
    if normalized in {"gaaraas", "garaas"}:
        if end_page is None:
            end_page = 100
        return scrape_gaaraas(start_page, end_page, progress_callback, headless)
    raise ValueError("source must be 'Dakar-Auto' or 'Gaaraas'")
