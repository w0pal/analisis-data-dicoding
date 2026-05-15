"""
Load module for the ETL pipeline.
Handles saving transformed data to various data repositories.
"""

import pandas as pd
import os


def save_to_csv(df, filepath="products.csv"):
    """
    Save a DataFrame to a CSV file.

    Args:
        df: pandas DataFrame with the cleaned product data.
        filepath: Path to the output CSV file (default: "products.csv").

    Returns:
        str: The filepath where the CSV was saved.

    Raises:
        ValueError: If the DataFrame is empty.
        IOError: If the file cannot be written.
    """
    try:
        if df is None or df.empty:
            raise ValueError("Cannot save empty DataFrame to CSV.")

        df.to_csv(filepath, index=False)
        print(f"[INFO] Data saved to CSV: {filepath} ({len(df)} records)")
        return filepath

    except ValueError as e:
        print(f"[ERROR] CSV save failed: {e}")
        raise
    except Exception as e:
        print(f"[ERROR] Unexpected error saving CSV to '{filepath}': {e}")
        raise


def save_to_google_sheets(df, spreadsheet_id, credentials_path="google-sheets-api.json"):
    """
    Save a DataFrame to a Google Sheets spreadsheet.

    Requires a Google Sheets API service account JSON credentials file.

    Args:
        df: pandas DataFrame with the cleaned product data.
        spreadsheet_id: The Google Sheets spreadsheet ID.
        credentials_path: Path to the service account JSON file.

    Returns:
        dict: The Google Sheets API response.

    Raises:
        ValueError: If the DataFrame is empty.
        FileNotFoundError: If the credentials file is not found.
        Exception: If the Google Sheets API call fails.
    """
    try:
        if df is None or df.empty:
            raise ValueError("Cannot save empty DataFrame to Google Sheets.")

        if not os.path.exists(credentials_path):
            raise FileNotFoundError(
                f"Google Sheets API credentials not found: {credentials_path}"
            )

        from google.oauth2.service_account import Credentials
        from googleapiclient.discovery import build

        SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
        credentials = Credentials.from_service_account_file(
            credentials_path, scopes=SCOPES
        )
        service = build("sheets", "v4", credentials=credentials)

        # Convert DataFrame to list of lists (header + data)
        values = [df.columns.tolist()] + df.astype(str).values.tolist()

        body = {"values": values}

        # Clear existing data first
        service.spreadsheets().values().clear(
            spreadsheetId=spreadsheet_id,
            range="Sheet1",
            body={},
        ).execute()

        # Write new data
        result = (
            service.spreadsheets()
            .values()
            .update(
                spreadsheetId=spreadsheet_id,
                range="Sheet1!A1",
                valueInputOption="RAW",
                body=body,
            )
            .execute()
        )

        print(
            f"[INFO] Data saved to Google Sheets: {result.get('updatedCells', 0)} cells updated."
        )
        return result

    except (ValueError, FileNotFoundError) as e:
        print(f"[ERROR] Google Sheets save failed: {e}")
        raise
    except Exception as e:
        print(f"[ERROR] Unexpected error saving to Google Sheets: {e}")
        raise


def save_to_postgresql(df, db_url, table_name="products"):
    """
    Save a DataFrame to a PostgreSQL database table.

    Uses SQLAlchemy to connect and write data.

    Args:
        df: pandas DataFrame with the cleaned product data.
        db_url: PostgreSQL connection URL
                (e.g., "postgresql://user:password@host:port/dbname").
        table_name: Name of the database table (default: "products").

    Returns:
        int: Number of rows inserted.

    Raises:
        ValueError: If the DataFrame is empty.
        Exception: If the database connection or write fails.
    """
    try:
        if df is None or df.empty:
            raise ValueError("Cannot save empty DataFrame to PostgreSQL.")

        from sqlalchemy import create_engine

        engine = create_engine(db_url)

        rows = df.to_sql(table_name, engine, if_exists="replace", index=False)
        print(
            f"[INFO] Data saved to PostgreSQL table '{table_name}': {len(df)} records."
        )
        return len(df)

    except ValueError as e:
        print(f"[ERROR] PostgreSQL save failed: {e}")
        raise
    except Exception as e:
        print(f"[ERROR] Unexpected error saving to PostgreSQL: {e}")
        raise
