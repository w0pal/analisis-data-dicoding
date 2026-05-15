"""
Transform module for the ETL pipeline.
Handles data cleaning and transformation of scraped product data.
"""

import pandas as pd
import re


EXCHANGE_RATE = 16000  # USD to IDR


def transform_data(products):
    """
    Transform raw scraped product data into clean, analysis-ready data.

    Applies the following transformations:
    - Removes invalid products (title == "Unknown Product")
    - Converts price from USD to IDR (Rp16,000 exchange rate)
    - Cleans rating to float
    - Extracts numeric value from Colors
    - Removes "Size: " prefix from Size column
    - Removes "Gender: " prefix from Gender column
    - Removes duplicates and null values
    - Ensures correct data types

    Args:
        products: list of dicts from the extract phase.

    Returns:
        pandas DataFrame with cleaned and transformed data.

    Raises:
        ValueError: If the input data is empty or invalid.
        KeyError: If required columns are missing.
    """
    try:
        if not products:
            raise ValueError("No products to transform. Input list is empty.")

        df = pd.DataFrame(products)

        # Validate required columns
        required_columns = ["Title", "Price", "Rating", "Colors", "Size", "Gender"]
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise KeyError(f"Missing required columns: {missing_columns}")

        # 1. Remove invalid products (Unknown Product)
        df = df[df["Title"] != "Unknown Product"]

        # 2. Clean and convert Price: "$xxx.xx" -> float in IDR
        df["Price"] = df["Price"].apply(clean_price)

        # 3. Clean Rating: "Rating: ⭐ 4.8 / 5" -> 4.8, remove invalid
        df["Rating"] = df["Rating"].apply(clean_rating)

        # 4. Clean Colors: "3 Colors" -> 3
        df["Colors"] = df["Colors"].apply(clean_colors)

        # 5. Clean Size: "Size: M" -> "M"
        df["Size"] = df["Size"].apply(clean_size)

        # 6. Clean Gender: "Gender: Men" -> "Men"
        df["Gender"] = df["Gender"].apply(clean_gender)

        # 7. Drop rows with any null/NaN values
        df = df.dropna()

        # 8. Drop duplicate rows
        df = df.drop_duplicates()

        # 9. Reset index
        df = df.reset_index(drop=True)

        # 10. Ensure correct data types
        df["Title"] = df["Title"].astype(str)
        df["Price"] = df["Price"].astype(float)
        df["Rating"] = df["Rating"].astype(float)
        df["Colors"] = df["Colors"].astype(int)
        df["Size"] = df["Size"].astype(str)
        df["Gender"] = df["Gender"].astype(str)

        print(f"[INFO] Data transformed successfully. {len(df)} records remaining.")
        return df

    except (ValueError, KeyError) as e:
        print(f"[ERROR] Transform failed: {e}")
        raise
    except Exception as e:
        print(f"[ERROR] Unexpected error during transformation: {e}")
        raise


def clean_price(price_str):
    """
    Clean a price string and convert from USD to IDR.

    Args:
        price_str: Raw price string (e.g., "$102.15" or "Price Unavailable").

    Returns:
        float price in IDR, or None if the price is invalid.

    Raises:
        TypeError: If price_str is not a string.
    """
    try:
        if not isinstance(price_str, str):
            return None

        price_str = price_str.strip()

        # Handle invalid prices
        if "Unavailable" in price_str or not price_str.startswith("$"):
            return None

        # Remove "$" and convert to float, then multiply by exchange rate
        price_usd = float(price_str.replace("$", "").replace(",", "").strip())
        price_idr = price_usd * EXCHANGE_RATE
        return price_idr

    except (ValueError, TypeError) as e:
        print(f"[WARNING] Could not parse price '{price_str}': {e}")
        return None


def clean_rating(rating_str):
    """
    Clean a rating string to extract the numeric rating.

    Args:
        rating_str: Raw rating string (e.g., "Rating: ⭐ 4.8 / 5" or "Rating: Not Rated").

    Returns:
        float rating value, or None if the rating is invalid.

    Raises:
        TypeError: If rating_str is not a string.
    """
    try:
        if not isinstance(rating_str, str):
            return None

        # Handle invalid ratings
        if "Invalid" in rating_str or "Not Rated" in rating_str:
            return None

        # Extract numeric rating using regex: capture digits and decimal
        match = re.search(r"(\d+\.?\d*)\s*/\s*5", rating_str)
        if match:
            return float(match.group(1))

        return None

    except (ValueError, TypeError) as e:
        print(f"[WARNING] Could not parse rating '{rating_str}': {e}")
        return None


def clean_colors(colors_str):
    """
    Clean a colors string to extract the numeric count.

    Args:
        colors_str: Raw colors string (e.g., "3 Colors").

    Returns:
        int number of colors, or None if the value is invalid.

    Raises:
        TypeError: If colors_str is not a string.
    """
    try:
        if not isinstance(colors_str, str):
            return None

        match = re.search(r"(\d+)", colors_str)
        if match:
            return int(match.group(1))

        return None

    except (ValueError, TypeError) as e:
        print(f"[WARNING] Could not parse colors '{colors_str}': {e}")
        return None


def clean_size(size_str):
    """
    Clean a size string by removing the 'Size: ' prefix.

    Args:
        size_str: Raw size string (e.g., "Size: M").

    Returns:
        str cleaned size value, or None if the value is invalid.

    Raises:
        TypeError: If size_str is not a string.
    """
    try:
        if not isinstance(size_str, str):
            return None

        cleaned = size_str.replace("Size:", "").strip()
        return cleaned if cleaned else None

    except (TypeError, AttributeError) as e:
        print(f"[WARNING] Could not parse size '{size_str}': {e}")
        return None


def clean_gender(gender_str):
    """
    Clean a gender string by removing the 'Gender: ' prefix.

    Args:
        gender_str: Raw gender string (e.g., "Gender: Men").

    Returns:
        str cleaned gender value, or None if the value is invalid.

    Raises:
        TypeError: If gender_str is not a string.
    """
    try:
        if not isinstance(gender_str, str):
            return None

        cleaned = gender_str.replace("Gender:", "").strip()
        return cleaned if cleaned else None

    except (TypeError, AttributeError) as e:
        print(f"[WARNING] Could not parse gender '{gender_str}': {e}")
        return None
