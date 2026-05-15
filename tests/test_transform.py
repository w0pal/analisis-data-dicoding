"""
Unit tests for the transform module.
"""

import pytest
import pandas as pd

from utils.transform import (
    transform_data,
    clean_price,
    clean_rating,
    clean_colors,
    clean_size,
    clean_gender,
    EXCHANGE_RATE,
)


# --- Sample data fixtures ---

def make_valid_product(title="T-shirt 2", price="$102.15", rating="Rating: ⭐ 3.9 / 5",
                       colors="3 Colors", size="Size: M", gender="Gender: Women",
                       timestamp="2025-01-01 12:00:00"):
    """Helper to create a valid product dict."""
    return {
        "Title": title,
        "Price": price,
        "Rating": rating,
        "Colors": colors,
        "Size": size,
        "Gender": gender,
        "timestamp": timestamp,
    }


def make_sample_products():
    """Create a sample list of products for testing."""
    return [
        make_valid_product("T-shirt 2", "$102.15", "Rating: ⭐ 3.9 / 5",
                           "3 Colors", "Size: M", "Gender: Women"),
        make_valid_product("Hoodie 3", "$496.88", "Rating: ⭐ 4.8 / 5",
                           "3 Colors", "Size: L", "Gender: Unisex"),
        make_valid_product("Unknown Product", "$100.00", "Rating: ⭐ Invalid Rating / 5",
                           "5 Colors", "Size: M", "Gender: Men"),
        make_valid_product("Pants 16", "Price Unavailable", "Rating: Not Rated",
                           "8 Colors", "Size: S", "Gender: Men"),
        make_valid_product("T-shirt 2", "$102.15", "Rating: ⭐ 3.9 / 5",
                           "3 Colors", "Size: M", "Gender: Women"),  # duplicate
    ]


class TestCleanPrice:
    """Tests for the clean_price function."""

    def test_valid_price(self):
        """Test conversion of a valid USD price to IDR."""
        result = clean_price("$102.15")
        expected = 102.15 * EXCHANGE_RATE
        assert result == expected

    def test_price_unavailable(self):
        """Test that 'Price Unavailable' returns None."""
        assert clean_price("Price Unavailable") is None

    def test_price_no_dollar(self):
        """Test that a price without $ returns None."""
        assert clean_price("102.15") is None

    def test_price_none_input(self):
        """Test that None input returns None."""
        assert clean_price(None) is None

    def test_price_integer_input(self):
        """Test that non-string input returns None."""
        assert clean_price(123) is None

    def test_price_empty_string(self):
        """Test that empty string returns None."""
        assert clean_price("") is None

    def test_price_with_comma(self):
        """Test that price with comma separator works."""
        result = clean_price("$1,234.56")
        expected = 1234.56 * EXCHANGE_RATE
        assert result == expected

    def test_price_with_whitespace(self):
        """Test that price with whitespace is handled."""
        result = clean_price("  $50.00  ")
        expected = 50.00 * EXCHANGE_RATE
        assert result == expected


class TestCleanRating:
    """Tests for the clean_rating function."""

    def test_valid_rating(self):
        """Test extraction of a valid numeric rating."""
        result = clean_rating("Rating: ⭐ 3.9 / 5")
        assert result == 3.9

    def test_integer_rating(self):
        """Test extraction of an integer rating."""
        result = clean_rating("Rating: ⭐ 4 / 5")
        assert result == 4.0

    def test_invalid_rating(self):
        """Test that 'Invalid Rating' returns None."""
        assert clean_rating("Rating: ⭐ Invalid Rating / 5") is None

    def test_not_rated(self):
        """Test that 'Not Rated' returns None."""
        assert clean_rating("Rating: Not Rated") is None

    def test_none_input(self):
        """Test that None input returns None."""
        assert clean_rating(None) is None

    def test_non_string_input(self):
        """Test that non-string input returns None."""
        assert clean_rating(42) is None

    def test_no_match(self):
        """Test that a string without a rating pattern returns None."""
        assert clean_rating("No rating here") is None


class TestCleanColors:
    """Tests for the clean_colors function."""

    def test_valid_colors(self):
        """Test extraction of numeric color count."""
        assert clean_colors("3 Colors") == 3

    def test_many_colors(self):
        """Test extraction of larger color count."""
        assert clean_colors("8 Colors") == 8

    def test_none_input(self):
        """Test that None input returns None."""
        assert clean_colors(None) is None

    def test_non_string_input(self):
        """Test that non-string input returns None."""
        assert clean_colors(42) is None

    def test_no_number(self):
        """Test that string without a number returns None."""
        assert clean_colors("Colors") is None


class TestCleanSize:
    """Tests for the clean_size function."""

    def test_valid_size(self):
        """Test removal of 'Size: ' prefix."""
        assert clean_size("Size: M") == "M"

    def test_size_xl(self):
        """Test with XL size."""
        assert clean_size("Size: XL") == "XL"

    def test_size_xxl(self):
        """Test with XXL size."""
        assert clean_size("Size: XXL") == "XXL"

    def test_none_input(self):
        """Test that None input returns None."""
        assert clean_size(None) is None

    def test_non_string_input(self):
        """Test that non-string input returns None."""
        assert clean_size(123) is None

    def test_empty_after_strip(self):
        """Test that empty string after removing prefix returns None."""
        assert clean_size("Size:") is None


class TestCleanGender:
    """Tests for the clean_gender function."""

    def test_valid_gender_men(self):
        """Test removal of 'Gender: ' prefix for Men."""
        assert clean_gender("Gender: Men") == "Men"

    def test_valid_gender_women(self):
        """Test removal of 'Gender: ' prefix for Women."""
        assert clean_gender("Gender: Women") == "Women"

    def test_valid_gender_unisex(self):
        """Test removal of 'Gender: ' prefix for Unisex."""
        assert clean_gender("Gender: Unisex") == "Unisex"

    def test_none_input(self):
        """Test that None input returns None."""
        assert clean_gender(None) is None

    def test_non_string_input(self):
        """Test that non-string input returns None."""
        assert clean_gender(123) is None

    def test_empty_after_strip(self):
        """Test that empty string after removing prefix returns None."""
        assert clean_gender("Gender:") is None


class TestTransformData:
    """Tests for the transform_data function."""

    def test_transform_removes_unknown_products(self):
        """Test that 'Unknown Product' entries are removed."""
        products = make_sample_products()
        df = transform_data(products)
        assert "Unknown Product" not in df["Title"].values

    def test_transform_removes_null_prices(self):
        """Test that rows with null prices (from Price Unavailable) are removed."""
        products = make_sample_products()
        df = transform_data(products)
        assert df["Price"].isna().sum() == 0

    def test_transform_converts_price_to_idr(self):
        """Test that prices are converted from USD to IDR."""
        products = [make_valid_product(price="$100.00")]
        df = transform_data(products)
        expected = 100.00 * EXCHANGE_RATE
        assert df["Price"].iloc[0] == expected

    def test_transform_removes_duplicates(self):
        """Test that duplicate rows are removed."""
        products = make_sample_products()
        df = transform_data(products)
        assert df.duplicated().sum() == 0

    def test_transform_cleans_rating(self):
        """Test that ratings are cleaned to float."""
        products = [make_valid_product(rating="Rating: ⭐ 4.5 / 5")]
        df = transform_data(products)
        assert df["Rating"].iloc[0] == 4.5
        assert df["Rating"].dtype == float

    def test_transform_cleans_colors(self):
        """Test that colors are cleaned to int."""
        products = [make_valid_product(colors="5 Colors")]
        df = transform_data(products)
        assert df["Colors"].iloc[0] == 5
        assert df["Colors"].dtype == int

    def test_transform_cleans_size(self):
        """Test that Size prefix is removed."""
        products = [make_valid_product(size="Size: XL")]
        df = transform_data(products)
        assert df["Size"].iloc[0] == "XL"

    def test_transform_cleans_gender(self):
        """Test that Gender prefix is removed."""
        products = [make_valid_product(gender="Gender: Unisex")]
        df = transform_data(products)
        assert df["Gender"].iloc[0] == "Unisex"

    def test_transform_preserves_timestamp(self):
        """Test that timestamp column is preserved."""
        products = [make_valid_product()]
        df = transform_data(products)
        assert "timestamp" in df.columns

    def test_transform_empty_list_raises(self):
        """Test that an empty list raises ValueError."""
        with pytest.raises(ValueError, match="empty"):
            transform_data([])

    def test_transform_missing_column_raises(self):
        """Test that missing required columns raises KeyError."""
        products = [{"Title": "Test"}]
        with pytest.raises(KeyError, match="Missing required columns"):
            transform_data(products)

    def test_transform_data_types(self):
        """Test that output DataFrame has correct data types."""
        products = [make_valid_product()]
        df = transform_data(products)

        assert pd.api.types.is_string_dtype(df["Title"])
        assert df["Price"].dtype == float
        assert df["Rating"].dtype == float
        assert df["Colors"].dtype == int
        assert pd.api.types.is_string_dtype(df["Size"])
        assert pd.api.types.is_string_dtype(df["Gender"])

    def test_transform_no_invalid_ratings(self):
        """Test that rows with invalid ratings are dropped."""
        products = [
            make_valid_product(rating="Rating: ⭐ Invalid Rating / 5"),
            make_valid_product("Hoodie 3", "$50.00", "Rating: ⭐ 4.0 / 5",
                               "2 Colors", "Size: L", "Gender: Men"),
        ]
        df = transform_data(products)
        # The first product should be dropped (invalid rating -> None -> dropna)
        assert len(df) == 1
        assert df["Title"].iloc[0] == "Hoodie 3"
