# Event Study Tester

Complete event study analysis tool based on eventstudytools.com methodology.

## Quick Start

### Using Excel File (Recommended)
```bash
python3 run_event_study_excel.py your_events.xlsx --estimation-window 252 --estimation-gap 20
```

### Using Interactive Mode
```bash
python3 run_event_study.py
```

### Using Python Code
```python
from event_study_tester import EventStudyTester

tester = EventStudyTester(
    days_prior=15,
    days_post=15,
    estimation_window=252,
    estimation_gap=20,
    independent_variable='SPY'
)

results = tester.run_event_study(
    excel_file='your_events.xlsx'
)
```

## Excel File Format

Required format:
```
Row 0: ['Days to Analyze', 'Pre Event', <days_prior>]
Row 1: [NaN, 'Post Event', <days_post>]
Row 2: [NaN, NaN, NaN] (optional empty row)
Row 3: ['Ticker', 'Event_Date', 'Benchmark']
Row 4+: Data rows
```

Example:
| Days to Analyze | Pre Event | 15 |
| | Post Event | 15 |
| | | |
| Ticker | Event_Date | Benchmark |
| AAPL | 2025-01-08 | SPY |
| AAPL | 2025-05-22 | QQQ |

## Output Files

- `event_study_summary_*.csv` - Summary statistics for each event
- `event_study_detailed_*.csv` - Daily abnormal returns and CAR
- `event_study_results.png` - Visualization plots

## Key Features

- ✅ Per-event benchmarks (different independent variable per event)
- ✅ Configuration from Excel file (days prior/post)
- ✅ OLS regression with 252-day estimation window
- ✅ 20-day gap between estimation end and event date
- ✅ Statistical significance testing
- ✅ Multiple event analysis in one run

## Documentation

- `EVENT_STUDY_README.md` - Full documentation
- `EXCEL_INPUT_GUIDE.md` - Excel format guide



