#!/usr/bin/env python3
"""
Sample Event Study Script
Using:
- Independent Variable: SPY
- Days Prior: 10
- Days Post: 10
- Ticker: AAPL (5 events on random dates in 2025)
"""

from event_study_tester import EventStudyTester

# Initialize event study tester
tester = EventStudyTester(
    days_prior=10,
    days_post=10,
    estimation_window=252,      # 252 days of estimation data
    estimation_gap=20,           # Estimation ends 20 days before event date
    independent_variable='SPY'   # Use SPY as independent variable
)

# Define tickers and event dates
tickers = ['AAPL', 'AAPL', 'AAPL', 'AAPL', 'AAPL']
event_dates = [
    '2025-01-08',
    '2025-05-22',
    '2025-09-16',
    '2025-10-14',
    '2025-11-27'
]

print("="*80)
print("SAMPLE EVENT STUDY")
print("="*80)
print(f"Independent Variable: SPY")
print(f"Days Prior: 10")
print(f"Days Post: 10")
print(f"Estimation Window: 252 days")
print(f"Estimation Gap: 20 days (estimation ends 20 days before event)")
print(f"Ticker: AAPL")
print(f"Number of Events: {len(event_dates)}")
print(f"Event Dates: {', '.join(event_dates)}")
print("="*80)
print()

# Run event study
results = tester.run_event_study(tickers, event_dates)

# Display results
print("\n" + "="*80)
print("EVENT STUDY RESULTS SUMMARY")
print("="*80)
print(results.to_string())

# Generate plots
print("\nGenerating plots...")
tester.plot_results()

# Export results
print("\nExporting results...")
tester.export_results()

print("\n" + "="*80)
print("Analysis complete!")
print("="*80)
print("Check event_study_results.png for visualizations")
print("Check event_study_summary_*.csv for summary results")
print("Check event_study_detailed_*.csv for detailed timeline data")

