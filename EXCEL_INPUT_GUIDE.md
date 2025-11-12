# Excel Input Guide for Event Study

The event study tester now supports reading event data directly from Excel files!

## Excel File Format

Your Excel file should have at least two columns:

| Ticker | Event_Date |
|--------|------------|
| AAPL   | 2020-01-15 |
| MSFT   | 2020-03-15 |
| TSLA   | 2020-06-10 |

**Required Columns:**
- **Ticker**: Stock ticker symbols (e.g., AAPL, MSFT, TSLA)
- **Event_Date**: Event dates in any date format (YYYY-MM-DD, MM/DD/YYYY, etc.)

## Usage Methods

### Method 1: Command Line Script (Recommended)

```bash
python3 run_event_study_excel.py <excel_file> [options]
```

**Example:**
```bash
python3 run_event_study_excel.py sample_events.xlsx \
  --days-prior 10 \
  --days-post 10 \
  --estimation-window 252 \
  --estimation-gap 20 \
  --independent-variable SPY
```

**Options:**
- `--days-prior`: Days before event (default: 5)
- `--days-post`: Days after event (default: 5)
- `--estimation-window`: Estimation window in days (default: 252)
- `--estimation-gap`: Gap between estimation end and event (default: 20)
- `--independent-variable`: Independent variable for OLS (default: market)
- `--sheet`: Sheet name or index (default: 0 = first sheet)
- `--ticker-col`: Column name for tickers (default: 'Ticker')
- `--date-col`: Column name for dates (default: 'Event_Date')
- `--output-dir`: Output directory (default: same as Excel file)

### Method 2: Interactive Mode

```bash
python3 run_event_study.py
```

When prompted:
1. Enter "y" when asked if you want to load from Excel
2. Enter the path to your Excel file
3. (Optional) Specify sheet name/number
4. (Optional) Specify column names if different from defaults

### Method 3: Python Code

```python
from event_study_tester import EventStudyTester

tester = EventStudyTester(
    days_prior=10,
    days_post=10,
    estimation_window=252,
    estimation_gap=20,
    independent_variable='SPY'
)

# Load from Excel
results = tester.run_event_study(
    excel_file='my_events.xlsx',
    excel_sheet=0,  # or sheet name
    excel_ticker_col='Ticker',
    excel_date_col='Event_Date'
)
```

## Custom Column Names

If your Excel file uses different column names:

```bash
python3 run_event_study_excel.py events.xlsx \
  --ticker-col "Symbol" \
  --date-col "Date"
```

Or in Python:
```python
results = tester.run_event_study(
    excel_file='events.xlsx',
    excel_ticker_col='Symbol',
    excel_date_col='Date'
)
```

## Multiple Sheets

To read from a specific sheet:

```bash
# By sheet name
python3 run_event_study_excel.py events.xlsx --sheet "Event Data"

# By sheet index (0 = first sheet, 1 = second sheet, etc.)
python3 run_event_study_excel.py events.xlsx --sheet 1
```

## Date Formats

The tool accepts various date formats:
- `2020-01-15` (YYYY-MM-DD)
- `01/15/2020` (MM/DD/YYYY)
- `15-Jan-2020` (DD-MMM-YYYY)
- Excel date serial numbers

Dates are automatically converted to YYYY-MM-DD format.

## Requirements

To read Excel files, you need `openpyxl`:

```bash
pip install openpyxl
```

For older .xls files, you may need `xlrd`:
```bash
pip install xlrd
```

## Example Excel Files

A sample Excel file (`sample_events.xlsx`) is included in the workspace with the format shown above.

## Error Handling

The tool will report errors if:
- Excel file doesn't exist
- Required columns are missing
- No valid events found in file
- openpyxl/xlrd not installed

Check the error message for details on what to fix.

