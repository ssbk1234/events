#!/usr/bin/env python3
"""
Simple interface to run event studies
Usage:
    python run_event_study.py
"""

from event_study_tester import EventStudyTester
import sys

def run_interactive():
    """Interactive mode for event study"""
    print("="*80)
    print("EVENT STUDY TESTER")
    print("="*80)
    print("Based on eventstudytools.com methodology\n")
    
    # Check for Excel file option
    use_excel = input("Do you want to load events from Excel file? (y/n, default: n): ").strip().lower() == 'y'
    
    tickers = []
    event_dates = []
    excel_file = None
    excel_sheet = 0
    excel_ticker_col = 'Ticker'
    excel_date_col = 'Event_Date'
    
    if use_excel:
        excel_file = input("Enter path to Excel file: ").strip()
        if not excel_file:
            print("No file provided, switching to manual input...")
            use_excel = False
        else:
            sheet_input = input("Sheet name or number (press Enter for first sheet): ").strip()
            if sheet_input:
                try:
                    excel_sheet = int(sheet_input)
                except:
                    excel_sheet = sheet_input
            
            ticker_col_input = input("Ticker column name (press Enter for 'Ticker'): ").strip()
            if ticker_col_input:
                excel_ticker_col = ticker_col_input
            
            date_col_input = input("Event date column name (press Enter for 'Event_Date'): ").strip()
            if date_col_input:
                excel_date_col = date_col_input
    
    # Get parameters
    try:
        days_prior = int(input("Enter number of days PRIOR to event (default: 5): ") or "5")
        days_post = int(input("Enter number of days POST event (default: 5): ") or "5")
        estimation_window = int(input("Enter estimation window size in days (default: 250): ") or "250")
        
        print("\nIndependent variable for OLS regression:")
        print("  - Enter 'market' or press Enter for default market benchmark")
        print("  - Enter a ticker symbol (e.g., 'SPY', 'QQQ')")
        print("  - Enter a file path to CSV data")
        print("  - Enter multiple tickers/paths separated by commas for multivariate regression")
        ind_var_input = input("Independent variable (default: market): ").strip()
        
        independent_variable = None
        if ind_var_input:
            if ',' in ind_var_input:
                # Multiple variables
                independent_variable = [v.strip() for v in ind_var_input.split(',')]
            else:
                independent_variable = ind_var_input if ind_var_input.lower() != 'market' else None
        
        if not use_excel:
            print("\nEnter tickers and event dates:")
            print("Format: TICKER:YYYY-MM-DD (one per line, empty line to finish)")
            print("Example: AAPL:2020-01-15")
            
            while True:
                line = input().strip()
                if not line:
                    break
                
                if ':' in line:
                    ticker, date = line.split(':', 1)
                    tickers.append(ticker.strip().upper())
                    event_dates.append(date.strip())
                else:
                    print(f"Invalid format. Use TICKER:YYYY-MM-DD format. Skipping: {line}")
            
            if not tickers:
                print("No events provided. Exiting.")
                return
        
        print(f"\nProcessing events...")
        
    except KeyboardInterrupt:
        print("\n\nCancelled by user.")
        return
    except ValueError as e:
        print(f"\nError: {e}")
        return
    
    # Run event study
    tester = EventStudyTester(
        days_prior=days_prior,
        days_post=days_post,
        estimation_window=estimation_window,
        independent_variable=independent_variable
    )
    
    if use_excel:
        results = tester.run_event_study(
            excel_file=excel_file,
            excel_sheet=excel_sheet,
            excel_ticker_col=excel_ticker_col,
            excel_date_col=excel_date_col
        )
    else:
        results = tester.run_event_study(tickers, event_dates)
    
    print("\n" + "="*80)
    print("EVENT STUDY RESULTS SUMMARY")
    print("="*80)
    print(results.to_string())
    
    # Plot and export
    tester.plot_results()
    tester.export_results()
    
    print("\n" + "="*80)
    print("Analysis complete!")
    print("="*80)
    print(f"Check event_study_results.png for visualizations")
    print(f"Check event_study_summary_*.csv for summary results")
    print(f"Check event_study_detailed_*.csv for detailed timeline data")


def run_from_args():
    """Run from command line arguments"""
    if len(sys.argv) < 5:
        print("Usage: python run_event_study.py <days_prior> <days_post> <ticker1:date1> [ticker2:date2] ...")
        print("Example: python run_event_study.py 5 5 AAPL:2020-01-15 MSFT:2020-03-15")
        return
    
    days_prior = int(sys.argv[1])
    days_post = int(sys.argv[2])
    
    tickers = []
    event_dates = []
    
    for arg in sys.argv[3:]:
        if ':' in arg:
            ticker, date = arg.split(':', 1)
            tickers.append(ticker.strip().upper())
            event_dates.append(date.strip())
        else:
            print(f"Warning: Invalid format '{arg}'. Use TICKER:YYYY-MM-DD")
    
    if not tickers:
        print("Error: No valid events provided.")
        return
    
    print(f"Running event study:")
    print(f"  Days prior: {days_prior}")
    print(f"  Days post: {days_post}")
    print(f"  Events: {len(tickers)}")
    
    tester = EventStudyTester(
        days_prior=days_prior,
        days_post=days_post
    )
    
    results = tester.run_event_study(tickers, event_dates)
    
    print("\n" + "="*80)
    print("EVENT STUDY RESULTS")
    print("="*80)
    print(results.to_string())
    
    tester.plot_results()
    tester.export_results()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_from_args()
    else:
        run_interactive()

