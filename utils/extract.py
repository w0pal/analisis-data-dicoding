"""
Extract module for the ETL pipeline.
Handles web scraping of product data from Fashion Studio website.
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime


BASE_URL = "https://fashion-studio.dicoding.dev/"
TOTAL_PAGES = 50


def fetch_page(session, page_number):
    """
    Fetch a single page from the Fashion Studio website.

    Args:
        session: requests.Session object for making HTTP requests.
        page_number: The page number to fetch (1-50).

    Returns:
        BeautifulSoup object of the parsed page HTML.

    Raises:
        requests.exceptions.RequestException: If the HTTP request fails.
        ValueError: If the page content cannot be parsed.
    """
    try:
        if page_number == 1:
            url = BASE_URL
        else:
            url = f"{BASE_URL}page{page_number}"

        response = session.get(url, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        return soup

    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Failed to fetch page {page_number}: {e}")
        raise
    except Exception as e:
        print(f"[ERROR] Unexpected error parsing page {page_number}: {e}")
        raise ValueError(f"Failed to parse page {page_number}: {e}")


def parse_product(card):
    """
    Parse a single product card element and extract product data.

    Args:
        card: BeautifulSoup element representing a product card (.collection-card).

    Returns:
        dict with keys: Title, Price, Rating, Colors, Size, Gender.
        Returns None if the card cannot be parsed.

    Raises:
        AttributeError: If required elements are missing from the card.
    """
    try:
        # Extract title
        title_el = card.select_one(".product-title")
        if title_el is None:
            raise AttributeError("Product title element not found.")
        title = title_el.get_text(strip=True)

        # Extract price - can be in .price-container > .price (span) or directly as p.price
        price_text = None
        price_container = card.select_one(".price-container .price")
        if price_container:
            price_text = price_container.get_text(strip=True)
        else:
            price_el = card.select_one("p.price")
            if price_el:
                price_text = price_el.get_text(strip=True)

        # Extract other details from p tags within .product-details
        details = card.select_one(".product-details")
        p_tags = details.find_all("p", style=True)

        rating = None
        colors = None
        size = None
        gender = None

        for p in p_tags:
            text = p.get_text(strip=True)
            if text.startswith("Rating:"):
                rating = text
            elif "Colors" in text:
                colors = text
            elif text.startswith("Size:"):
                size = text
            elif text.startswith("Gender:"):
                gender = text

        return {
            "Title": title,
            "Price": price_text,
            "Rating": rating,
            "Colors": colors,
            "Size": size,
            "Gender": gender,
        }

    except AttributeError as e:
        print(f"[ERROR] Failed to parse product card: {e}")
        raise
    except Exception as e:
        print(f"[ERROR] Unexpected error parsing product card: {e}")
        return None


def scrape_page(session, page_number):
    """
    Scrape all products from a single page.

    Args:
        session: requests.Session object.
        page_number: The page number to scrape.

    Returns:
        list of dicts, each representing a product.

    Raises:
        Exception: If scraping the page fails.
    """
    try:
        soup = fetch_page(session, page_number)
        cards = soup.select(".collection-card")

        if not cards:
            print(f"[WARNING] No product cards found on page {page_number}.")
            return []

        products = []
        for card in cards:
            product = parse_product(card)
            if product is not None:
                products.append(product)

        return products

    except Exception as e:
        print(f"[ERROR] Failed to scrape page {page_number}: {e}")
        raise


def scrape_main(total_pages=TOTAL_PAGES):
    """
    Main scraping function that extracts data from all pages.

    Scrapes product data from pages 1 to total_pages of the Fashion Studio
    website and adds a timestamp column.

    Args:
        total_pages: Number of pages to scrape (default: 50).

    Returns:
        list of dicts containing all scraped product data with timestamp.

    Raises:
        Exception: If the overall scraping process fails.
    """
    try:
        all_products = []
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        session = requests.Session()

        for page in range(1, total_pages + 1):
            print(f"[INFO] Scraping page {page}/{total_pages}...")
            products = scrape_page(session, page)

            # Add timestamp to each product
            for product in products:
                product["timestamp"] = timestamp

            all_products.extend(products)

        print(f"[INFO] Total products scraped: {len(all_products)}")
        return all_products

    except Exception as e:
        print(f"[ERROR] Scraping failed: {e}")
        raise
