"""Project-wide paths and constants."""

from pathlib import Path

# Folder layout ---------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "sales.csv"
CLEAN_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "sales_clean.csv"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
SUMMARY_REPORT_PATH = REPORTS_DIR / "summary_report.md"
CLEANING_LOG_PATH = REPORTS_DIR / "cleaning_log.csv"

# Business rules --------------------------------------------------------
# Words that may appear instead of digits in the quantity column.
NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}

# Date formats seen in the raw file, tried in this order.
DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%B %d, %Y"]

UNKNOWN = "Unknown"

# Display -----------------------------------------------------------------
# True  -> show each chart (PyCharm "Plots" window) as well as saving it.
# False -> only save the PNG files (faster; useful for batch runs).
SHOW_PLOTS = True
