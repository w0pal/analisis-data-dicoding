# ETL Pipeline — Progress Log

## Project: Fashion Studio Competitor Analysis (Dicoding Submission)

---

## Session 1 — 2026-05-15

### Objective
Build an ETL pipeline for the Dicoding "Belajar Fundamental Pemrosesan Data" submission targeting **Advanced (4 pts)** on all 3 criteria.

---

### Phase 1: Research — Website Analysis

- Inspected https://fashion-studio.dicoding.dev/ HTML structure
- Identified CSS selectors:
  - Product cards: `.collection-card`
  - Title: `.product-title`
  - Price (normal): `.price-container .price` → `<span class="price">$102.15</span>`
  - Price (unavailable): `<p class="price">Price Unavailable</p>` (no `.price-container`)
  - Rating/Colors/Size/Gender: `<p style="...">` tags inside `.product-details`
- Pagination: 50 pages, URL pattern is `/page2`, `/page3`, etc.
- Each page has 20 product cards → 1000 total products

---

### Phase 2: Build ETL Pipeline

#### Extract (`utils/extract.py`)
- `fetch_page()` — fetches a single page with requests.Session
- `parse_product()` — parses a `.collection-card` into a dict with Title, Price, Rating, Colors, Size, Gender
- `scrape_page()` — scrapes all products from one page
- `scrape_main()` — orchestrates scraping across all 50 pages, adds `timestamp` column
- All functions have error handling (try/except)

#### Transform (`utils/transform.py`)
- `clean_price()` — converts `"$102.15"` → `1634400.0` (IDR at Rp16,000 rate); `"Price Unavailable"` → `None`
- `clean_rating()` — extracts `3.9` from `"Rating: ⭐ 3.9 / 5"`; `"Invalid Rating"` / `"Not Rated"` → `None`
- `clean_colors()` — extracts `3` from `"3 Colors"`
- `clean_size()` — strips `"Size: "` prefix → `"M"`
- `clean_gender()` — strips `"Gender: "` prefix → `"Men"`
- `transform_data()` — main function that applies all cleaning, removes "Unknown Product", drops nulls/duplicates, enforces correct dtypes
- All functions have error handling

#### Load (`utils/load.py`)
- `save_to_csv()` — saves DataFrame to CSV file
- `save_to_google_sheets()` — saves to Google Sheets via API
- `save_to_postgresql()` — saves to PostgreSQL via SQLAlchemy
- All functions have error handling

#### Main (`main.py`)
- Orchestrates Extract → Transform → Load phases
- Saves to CSV and Google Sheets

---

### Phase 3: Unit Tests

#### Tests Created
- `tests/test_extract.py` — 14 tests (fetch_page, parse_product, scrape_page, scrape_main with mocks)
- `tests/test_transform.py` — 45 tests (all clean_* functions + transform_data)
- `tests/test_load.py` — 13 tests (CSV, Google Sheets, PostgreSQL with mocks)

#### Results
```
72 passed, 0 failed
Coverage: 86% (Advanced requires 80%+)
  - utils/extract.py:    93%
  - utils/load.py:       83%
  - utils/transform.py:  80%
```

---

### Phase 4: Pipeline Execution

Ran the ETL pipeline successfully:
```
[EXTRACT]   1000 products scraped (50 pages × 20 products)
[TRANSFORM] 867 clean records remaining
             - Removed "Unknown Product" entries
             - Removed "Price Unavailable" / invalid price entries
             - Removed "Invalid Rating" / "Not Rated" entries
             - Removed duplicate rows
             - Removed rows with null values
[LOAD]      Saved to products.csv (867 records)
[LOAD]      Saved to Google Sheets ✅
```

---

### Phase 5: Google Sheets Setup

#### Steps Completed
1. ✅ Created Google Cloud project `analisis-data-dicoding`
2. ✅ Enabled Google Sheets API
3. ✅ Created Service Account (skipped optional role)
4. ✅ Downloaded JSON key → saved as `google-sheets-api.json`
5. ✅ Created Google Spreadsheet
6. ✅ Shared spreadsheet with service account email as **Editor**
7. ✅ Set "Anyone with the link" to **Editor** (for Dicoding reviewer)
8. ✅ Updated `main.py` with Spreadsheet ID
9. ✅ Installed Google API packages
10. ✅ Re-ran pipeline — Google Sheets saving works!

#### Issues Encountered & Resolved
- **403 Permission Error**: Service account email wasn't shared as Editor on the spreadsheet. Fixed by sharing `analisis-data-dicoding-175@analisis-data-dicoding.iam.gserviceaccount.com` with Editor access.

---

### Phase 6: Repository Cleanup

- Created `.example` files for sensitive data:
  - `main.py.example` — Spreadsheet ID replaced with placeholder
  - `google-sheets-api.json.example` — Credentials replaced with placeholders
- Updated `.gitignore` to exclude:
  - `*env` (virtual environment)
  - `__pycache__/`
  - `.pytest_cache`
  - `google-sheets-api.json` (sensitive credentials)
  - `main.py` (contains real Spreadsheet ID)
- Note: `__init__.py` files are NOT gitignored — they are required for Python package imports

---

### Final File Structure

```
analisis-data-dicoding/
├── tests/
│   ├── __init__.py
│   ├── test_extract.py
│   ├── test_transform.py
│   └── test_load.py
├── utils/
│   ├── __init__.py
│   ├── extract.py
│   ├── transform.py
│   └── load.py
├── docs/
│   └── progress.md              ← this file
├── main.py                      (gitignored — has real Spreadsheet ID)
├── main.py.example              (template for submission)
├── google-sheets-api.json       (gitignored — has real credentials)
├── google-sheets-api.json.example (template for submission)
├── requirements.txt
├── submission.txt
├── products.csv                 (867 clean records)
└── .gitignore
```

---

### Criteria Scorecard

| Criteria | Target | Status |
|----------|--------|--------|
| 1. Modular ETL Pipeline | Advanced (4 pts) | ✅ Modular code, error handling, timestamp |
| 2. Data Repositories | Skilled (3 pts) | ✅ CSV + Google Sheets working |
| 3. Unit Tests | Advanced (4 pts) | ✅ 72 tests, 86% coverage |

### Expected Grade
- Total Points: 4 + 3 + 4 = 11
- Nilai Akhir: 11 / 3 = **3.67 (Bintang 4 — Skilled)**
- To reach Advanced (4 pts) on Criteria 2, would need to add PostgreSQL as a third repository
