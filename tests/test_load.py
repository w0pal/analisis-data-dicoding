"""
Unit tests for the load module.
"""

import pytest
import pandas as pd
import os
from unittest.mock import patch, MagicMock

from utils.load import save_to_csv, save_to_google_sheets, save_to_postgresql


# --- Sample DataFrame fixture ---

def make_sample_dataframe():
    """Create a sample cleaned DataFrame for testing."""
    data = {
        "Title": ["T-shirt 2", "Hoodie 3", "Pants 4"],
        "Price": [1634400.0, 7950080.0, 7476960.0],
        "Rating": [3.9, 4.8, 3.3],
        "Colors": [3, 3, 3],
        "Size": ["M", "L", "XL"],
        "Gender": ["Women", "Unisex", "Men"],
        "timestamp": [
            "2025-01-01 12:00:00",
            "2025-01-01 12:00:00",
            "2025-01-01 12:00:00",
        ],
    }
    return pd.DataFrame(data)


class TestSaveToCSV:
    """Tests for the save_to_csv function."""

    def test_save_csv_success(self, tmp_path):
        """Test that CSV file is created successfully."""
        df = make_sample_dataframe()
        filepath = str(tmp_path / "test_products.csv")

        result = save_to_csv(df, filepath)

        assert result == filepath
        assert os.path.exists(filepath)

    def test_save_csv_content(self, tmp_path):
        """Test that the CSV file has the correct content."""
        df = make_sample_dataframe()
        filepath = str(tmp_path / "test_products.csv")

        save_to_csv(df, filepath)

        loaded_df = pd.read_csv(filepath)
        assert len(loaded_df) == 3
        assert list(loaded_df.columns) == list(df.columns)
        assert loaded_df["Title"].iloc[0] == "T-shirt 2"

    def test_save_csv_empty_dataframe_raises(self, tmp_path):
        """Test that saving an empty DataFrame raises ValueError."""
        df = pd.DataFrame()
        filepath = str(tmp_path / "empty.csv")

        with pytest.raises(ValueError, match="empty"):
            save_to_csv(df, filepath)

    def test_save_csv_none_dataframe_raises(self, tmp_path):
        """Test that saving None raises ValueError."""
        filepath = str(tmp_path / "none.csv")

        with pytest.raises(ValueError, match="empty"):
            save_to_csv(None, filepath)

    def test_save_csv_preserves_data_types(self, tmp_path):
        """Test that the saved CSV preserves data correctly when re-read."""
        df = make_sample_dataframe()
        filepath = str(tmp_path / "test_types.csv")

        save_to_csv(df, filepath)
        loaded = pd.read_csv(filepath)

        assert loaded["Price"].dtype == float
        assert loaded["Rating"].dtype == float
        assert loaded["Colors"].dtype == int

    def test_save_csv_returns_filepath(self, tmp_path):
        """Test that save_to_csv returns the filepath."""
        df = make_sample_dataframe()
        filepath = str(tmp_path / "test_return.csv")

        result = save_to_csv(df, filepath)
        assert result == filepath


class TestSaveToGoogleSheets:
    """Tests for the save_to_google_sheets function."""

    def test_empty_dataframe_raises(self):
        """Test that saving an empty DataFrame raises ValueError."""
        df = pd.DataFrame()
        with pytest.raises(ValueError, match="empty"):
            save_to_google_sheets(df, "fake_id")

    def test_none_dataframe_raises(self):
        """Test that saving None raises ValueError."""
        with pytest.raises(ValueError, match="empty"):
            save_to_google_sheets(None, "fake_id")

    def test_missing_credentials_raises(self):
        """Test that missing credentials file raises FileNotFoundError."""
        df = make_sample_dataframe()
        with pytest.raises(FileNotFoundError, match="credentials"):
            save_to_google_sheets(df, "fake_id", "nonexistent_credentials.json")

    def test_google_sheets_with_mock(self, tmp_path):
        """Test Google Sheets saving with mocked API calls."""
        df = make_sample_dataframe()

        # Create a fake credentials file
        creds_path = str(tmp_path / "fake_creds.json")
        with open(creds_path, "w") as f:
            f.write('{"type": "service_account"}')

        # Mock the google modules at the import location within the function
        mock_creds_class = MagicMock()
        mock_creds_instance = MagicMock()
        mock_creds_class.from_service_account_file.return_value = mock_creds_instance

        mock_service = MagicMock()
        mock_sheets = MagicMock()
        mock_values = MagicMock()
        mock_clear = MagicMock()
        mock_update = MagicMock()

        mock_service.spreadsheets.return_value = mock_sheets
        mock_sheets.values.return_value = mock_values
        mock_values.clear.return_value = mock_clear
        mock_clear.execute.return_value = {}
        mock_values.update.return_value = mock_update
        mock_update.execute.return_value = {"updatedCells": 28}

        mock_build = MagicMock(return_value=mock_service)

        # Patch at the point of import inside the function
        import sys
        mock_google = MagicMock()
        mock_google.oauth2.service_account.Credentials = mock_creds_class
        mock_googleapiclient = MagicMock()
        mock_googleapiclient.discovery.build = mock_build

        with patch.dict(sys.modules, {
            "google": mock_google,
            "google.oauth2": mock_google.oauth2,
            "google.oauth2.service_account": mock_google.oauth2.service_account,
            "googleapiclient": mock_googleapiclient,
            "googleapiclient.discovery": mock_googleapiclient.discovery,
        }):
            result = save_to_google_sheets(df, "test_spreadsheet_id", creds_path)
            assert result["updatedCells"] == 28


class TestSaveToPostgreSQL:
    """Tests for the save_to_postgresql function."""

    def test_empty_dataframe_raises(self):
        """Test that saving an empty DataFrame raises ValueError."""
        df = pd.DataFrame()
        with pytest.raises(ValueError, match="empty"):
            save_to_postgresql(df, "postgresql://fake:fake@localhost/fake")

    def test_none_dataframe_raises(self):
        """Test that saving None raises ValueError."""
        with pytest.raises(ValueError, match="empty"):
            save_to_postgresql(None, "postgresql://fake:fake@localhost/fake")

    def test_postgresql_with_mock(self):
        """Test PostgreSQL saving with mocked SQLAlchemy engine."""
        import sys

        df = make_sample_dataframe()

        mock_engine = MagicMock()
        mock_create_engine = MagicMock(return_value=mock_engine)

        mock_sqlalchemy = MagicMock()
        mock_sqlalchemy.create_engine = mock_create_engine

        with patch.dict(sys.modules, {
            "sqlalchemy": mock_sqlalchemy,
        }):
            with patch.object(pd.DataFrame, "to_sql", return_value=3):
                result = save_to_postgresql(
                    df, "postgresql://user:pass@localhost:5432/testdb"
                )
                assert result == 3
