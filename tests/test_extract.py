"""
Unit tests for the extract module.
"""

import pytest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup

from utils.extract import fetch_page, parse_product, scrape_page, scrape_main


# --- Sample HTML fixtures ---

SAMPLE_CARD_VALID_HTML = """
<div class="collection-card">
    <div style="position: relative;">
        <img alt="T-shirt 2" class="collection-image" src="https://picsum.photos/280/350?random=2"/>
    </div>
    <div class="product-details">
        <h3 class="product-title">T-shirt 2</h3>
        <div class="price-container">
            <span class="price">$102.15</span>
        </div>
        <p style="font-size: 14px; color: #777;">Rating: ⭐ 3.9 / 5</p>
        <p style="font-size: 14px; color: #777;">3 Colors</p>
        <p style="font-size: 14px; color: #777;">Size: M</p>
        <p style="font-size: 14px; color: #777;">Gender: Women</p>
    </div>
</div>
"""

SAMPLE_CARD_UNKNOWN_HTML = """
<div class="collection-card">
    <div style="position: relative;">
        <img alt="Unknown Product" class="collection-image" src="https://picsum.photos/280/350?random=1"/>
    </div>
    <div class="product-details">
        <h3 class="product-title">Unknown Product</h3>
        <div class="price-container">
            <span class="price">$100.00</span>
        </div>
        <p style="font-size: 14px; color: #777;">Rating: ⭐ Invalid Rating / 5</p>
        <p style="font-size: 14px; color: #777;">5 Colors</p>
        <p style="font-size: 14px; color: #777;">Size: M</p>
        <p style="font-size: 14px; color: #777;">Gender: Men</p>
    </div>
</div>
"""

SAMPLE_CARD_PRICE_UNAVAILABLE_HTML = """
<div class="collection-card">
    <div style="position: relative;">
        <img alt="Pants 16" class="collection-image" src="https://picsum.photos/280/350?random=16"/>
    </div>
    <div class="product-details">
        <h3 class="product-title">Pants 16</h3>
        <p class="price">Price Unavailable</p>
        <p style="font-size: 14px; color: #777;">Rating: Not Rated</p>
        <p style="font-size: 14px; color: #777;">8 Colors</p>
        <p style="font-size: 14px; color: #777;">Size: S</p>
        <p style="font-size: 14px; color: #777;">Gender: Men</p>
    </div>
</div>
"""

SAMPLE_PAGE_HTML = """
<html>
<body>
    <div class="collection-grid">
        {card1}
        {card2}
    </div>
    <ul class="pager pagination">
        <li class="page-item previous disabled"><span class="page-link">Previous</span></li>
        <li class="page-item current"><span class="page-link">1 of 50</span></li>
        <li class="page-item next"><a class="page-link" href="/page2">Next</a></li>
    </ul>
</body>
</html>
""".format(card1=SAMPLE_CARD_VALID_HTML, card2=SAMPLE_CARD_UNKNOWN_HTML)


class TestFetchPage:
    """Tests for the fetch_page function."""

    @patch("utils.extract.requests.Session")
    def test_fetch_page_success(self, mock_session_class):
        """Test that fetch_page returns a BeautifulSoup object on success."""
        mock_session = MagicMock()
        mock_response = MagicMock()
        mock_response.text = SAMPLE_PAGE_HTML
        mock_response.raise_for_status = MagicMock()
        mock_session.get.return_value = mock_response

        result = fetch_page(mock_session, 1)

        assert isinstance(result, BeautifulSoup)
        mock_session.get.assert_called_once()

    @patch("utils.extract.requests.Session")
    def test_fetch_page_page2_url(self, mock_session_class):
        """Test that page 2+ uses the correct URL format."""
        mock_session = MagicMock()
        mock_response = MagicMock()
        mock_response.text = SAMPLE_PAGE_HTML
        mock_response.raise_for_status = MagicMock()
        mock_session.get.return_value = mock_response

        fetch_page(mock_session, 5)

        call_args = mock_session.get.call_args
        assert "page5" in call_args[0][0]

    @patch("utils.extract.requests.Session")
    def test_fetch_page_network_error(self, mock_session_class):
        """Test that fetch_page raises on network error."""
        import requests

        mock_session = MagicMock()
        mock_session.get.side_effect = requests.exceptions.ConnectionError("Network error")

        with pytest.raises(requests.exceptions.ConnectionError):
            fetch_page(mock_session, 1)

    @patch("utils.extract.requests.Session")
    def test_fetch_page_http_error(self, mock_session_class):
        """Test that fetch_page raises on HTTP error."""
        import requests

        mock_session = MagicMock()
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("404")
        mock_session.get.return_value = mock_response

        with pytest.raises(requests.exceptions.HTTPError):
            fetch_page(mock_session, 999)


class TestParseProduct:
    """Tests for the parse_product function."""

    def test_parse_valid_product(self):
        """Test parsing a valid product card."""
        soup = BeautifulSoup(SAMPLE_CARD_VALID_HTML, "html.parser")
        card = soup.select_one(".collection-card")
        result = parse_product(card)

        assert result is not None
        assert result["Title"] == "T-shirt 2"
        assert result["Price"] == "$102.15"
        assert "3.9" in result["Rating"]
        assert result["Colors"] == "3 Colors"
        assert result["Size"] == "Size: M"
        assert result["Gender"] == "Gender: Women"

    def test_parse_unknown_product(self):
        """Test parsing an 'Unknown Product' card."""
        soup = BeautifulSoup(SAMPLE_CARD_UNKNOWN_HTML, "html.parser")
        card = soup.select_one(".collection-card")
        result = parse_product(card)

        assert result is not None
        assert result["Title"] == "Unknown Product"
        assert "Invalid Rating" in result["Rating"]

    def test_parse_price_unavailable(self):
        """Test parsing a card with 'Price Unavailable'."""
        soup = BeautifulSoup(SAMPLE_CARD_PRICE_UNAVAILABLE_HTML, "html.parser")
        card = soup.select_one(".collection-card")
        result = parse_product(card)

        assert result is not None
        assert result["Title"] == "Pants 16"
        assert result["Price"] == "Price Unavailable"
        assert "Not Rated" in result["Rating"]

    def test_parse_product_missing_title(self):
        """Test that parsing fails when the title element is missing."""
        html = '<div class="collection-card"><div class="product-details"></div></div>'
        soup = BeautifulSoup(html, "html.parser")
        card = soup.select_one(".collection-card")

        with pytest.raises(AttributeError):
            parse_product(card)


class TestScrapePage:
    """Tests for the scrape_page function."""

    @patch("utils.extract.fetch_page")
    def test_scrape_page_returns_products(self, mock_fetch_page):
        """Test that scrape_page returns a list of products."""
        mock_fetch_page.return_value = BeautifulSoup(SAMPLE_PAGE_HTML, "html.parser")

        mock_session = MagicMock()
        result = scrape_page(mock_session, 1)

        assert isinstance(result, list)
        assert len(result) == 2
        assert result[0]["Title"] == "T-shirt 2"
        assert result[1]["Title"] == "Unknown Product"

    @patch("utils.extract.fetch_page")
    def test_scrape_page_empty(self, mock_fetch_page):
        """Test that scrape_page returns an empty list for empty page."""
        mock_fetch_page.return_value = BeautifulSoup(
            "<html><body></body></html>", "html.parser"
        )

        mock_session = MagicMock()
        result = scrape_page(mock_session, 1)

        assert result == []

    @patch("utils.extract.fetch_page")
    def test_scrape_page_fetch_error(self, mock_fetch_page):
        """Test that scrape_page raises when fetch fails."""
        mock_fetch_page.side_effect = Exception("Fetch failed")

        mock_session = MagicMock()
        with pytest.raises(Exception, match="Fetch failed"):
            scrape_page(mock_session, 1)


class TestScrapeMain:
    """Tests for the scrape_main function."""

    @patch("utils.extract.requests.Session")
    @patch("utils.extract.scrape_page")
    def test_scrape_main_collects_all_pages(self, mock_scrape_page, mock_session_class):
        """Test that scrape_main iterates over all pages and collects products."""
        mock_scrape_page.return_value = [
            {
                "Title": "Test Product",
                "Price": "$50.00",
                "Rating": "Rating: ⭐ 4.0 / 5",
                "Colors": "3 Colors",
                "Size": "Size: M",
                "Gender": "Gender: Men",
            }
        ]

        result = scrape_main(total_pages=3)

        assert len(result) == 3  # 1 product per page x 3 pages
        assert mock_scrape_page.call_count == 3
        # Each product should have a timestamp
        assert "timestamp" in result[0]

    @patch("utils.extract.requests.Session")
    @patch("utils.extract.scrape_page")
    def test_scrape_main_adds_timestamp(self, mock_scrape_page, mock_session_class):
        """Test that scrape_main adds a timestamp to each product."""
        mock_scrape_page.return_value = [
            {
                "Title": "Test",
                "Price": "$10.00",
                "Rating": "Rating: ⭐ 4.0 / 5",
                "Colors": "2 Colors",
                "Size": "Size: S",
                "Gender": "Gender: Women",
            }
        ]

        result = scrape_main(total_pages=1)

        assert "timestamp" in result[0]
        assert isinstance(result[0]["timestamp"], str)
        assert len(result[0]["timestamp"]) > 0

    @patch("utils.extract.requests.Session")
    @patch("utils.extract.scrape_page")
    def test_scrape_main_error_handling(self, mock_scrape_page, mock_session_class):
        """Test that scrape_main raises on scrape error."""
        mock_scrape_page.side_effect = Exception("Connection failed")

        with pytest.raises(Exception, match="Connection failed"):
            scrape_main(total_pages=1)
