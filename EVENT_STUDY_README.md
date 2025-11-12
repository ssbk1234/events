# Event Study Tester

An event study analysis tool based on the methodology from [eventstudytools.com](https://www.eventstudytools.com). This tool calculates abnormal returns and cumulative abnormal returns (CAR) around specified event dates.

## Features

- **Market Model**: Calculates expected returns using the standard market model (alpha + beta * market return)
- **Abnormal Returns**: Computes abnormal returns for each day in the event window
- **Cumulative Abnormal Returns (CAR)**: Tracks cumulative abnormal returns over the event window
- **Statistical Testing**: Provides t-statistics and p-values for significance testing
- **Visualization**: Generates plots showing abnormal returns and CAR patterns
- **Multiple Events**: Supports analyzing multiple tickers and event dates in one run

## Input Parameters

- **days_prior**: Number of trading days before the event to include in the event window
- **days_post**: Number of trading days after the event to include in the event window  
- **tickers**: List of stock ticker symbols (e.g., 'AAPL', 'MSFT')
- **event_dates**: List of event dates in YYYY-MM-DD format (must match number of tickers)
- **estimation_window**: Number of trading days before the event window to use for estimating market model parameters (default: 250)

## Usage

### Method 1: Interactive Mode

Run the interactive script:

```bash
python run_event_study.py
```

The script will prompt you for:
- Number of days prior to event
- Number of days post event
- Estimation window size
- Tickers and event dates (format: `TICKER:YYYY-MM-DD`)

### Method 2: Command Line Arguments

```bash
python run_event_study.py <days_prior> <days_post> <ticker1:date1> [ticker2:date2] ...
```

Example:
```bash
python run_event_study.py 5 5 AAPL:2020-01-15 MSFT:2020-03-15
```

### Method 3: Python Script

```python
from event_study_tester import EventStudyTester

# Initialize tester
tester = EventStudyTester(
    days_prior=5,      # 5 days before event
    days_post=5,       # 5 days after event
    estimation_window=250  # Use 250 days for estimation
)

# Run event study
tickers = ['AAPL', 'MSFT']
event_dates = ['2020-01-15', '2020-03-15']

results = tester.run_event_study(tickers, event_dates)

# View results
print(results)

# Generate plots
tester.plot_results()

# Export to CSV
tester.export_results()
```

## Data Requirements

The tool needs:
1. **Stock data**: CSV files with columns: Date, Close (and optionally Open, High, Low, Volume)
   - Files should be named `{ticker}_data.csv` (case-insensitive)
   - Or you can provide file paths directly (see code)
   
2. **Market benchmark data**: A market index data file
   - Automatically searches for `sp500_total_return_daily.csv` or `nasdaq100_qqq_data.csv`
   - Or specify a market benchmark ticker

The tool can also download data from yfinance if:
- Data files are not found locally
- yfinance is installed

## Output

The tool generates:

1. **Summary CSV** (`event_study_summary_*.csv`):
   - One row per event
   - Includes: ticker, event date, alpha, beta, mean AR, total CAR, test statistics, p-values

2. **Detailed CSV** (`event_study_detailed_*.csv`):
   - One row per day per event
   - Includes: ticker, event date, relative day, abnormal return, cumulative abnormal return

3. **Visualization** (`event_study_results.png`):
   - Average abnormal returns by day
   - Average cumulative abnormal returns
   - CAR by ticker
   - Summary statistics

## Methodology

Based on standard event study methodology:

1. **Estimation Window**: Uses trading days prior to the event window to estimate market model parameters (alpha and beta) using OLS regression.

2. **Event Window**: Defines the period around the event (days_prior + event day + days_post) where abnormal returns are calculated.

3. **Expected Returns**: Calculated using the market model: E[R] = alpha + beta * R_market

4. **Abnormal Returns**: AR = R_actual - E[R]

5. **Cumulative Abnormal Returns**: CAR = sum of ARs over event window

6. **Statistical Testing**: 
   - Standardized t-tests for mean AR and total CAR
   - P-values indicate statistical significance (typically < 0.05)

## Example Results Interpretation

- **Significant CAR**: P-value < 0.05 indicates the event had a statistically significant impact on stock returns
- **Positive CAR**: Stock outperformed the market after the event
- **Negative CAR**: Stock underperformed the market after the event
- **Beta**: Measures stock's sensitivity to market movements

## References

- EventStudyTools.com: https://www.eventstudytools.com
- Standard event study methodology in finance research
- Market model and test statistics based on academic literature

