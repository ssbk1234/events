#!/usr/bin/env python3
"""
Excel-based Event Study Runner
Reads event data from Excel file and runs event study
"""

from event_study_tester import EventStudyTester
import sys
import argparse

def main():
    parser = argparse.ArgumentParser(
        description='Run event study from Excel file',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example Excel file format:
  Ticker  | Event_Date
  --------|------------
  AAPL    | 2020-01-15
  MSFT    | 2020-03-15
  TSLA    | 2020-06-10

Required columns:
  - Ticker (or specify with --ticker-col)
  - Event_Date (or specify with --date-col)
        """
    )
    
    parser.add_argument('excel_file', type=str, help='Path to Excel file with event data')
    parser.add_argument('--days-prior', type=int, default=5, help='Days before event (default: 5)')
    parser.add_argument('--days-post', type=int, default=5, help='Days after event (default: 5)')
    parser.add_argument('--estimation-window', type=int, default=252, help='Estimation window in days (default: 252)')
    parser.add_argument('--estimation-gap', type=int, default=20, help='Gap between estimation end and event date (default: 20)')
    parser.add_argument('--independent-variable', type=str, default=None, 
                       help='Independent variable for OLS (ticker or file path, default: market)')
    parser.add_argument('--sheet', type=str, default=0, 
                       help='Sheet name or index (default: 0)')
    parser.add_argument('--ticker-col', type=str, default='Ticker',
                       help='Column name for tickers (default: Ticker)')
    parser.add_argument('--date-col', type=str, default='Event_Date',
                       help='Column name for event dates (default: Event_Date)')
    parser.add_argument('--output-dir', type=str, default=None,
                       help='Output directory for results (default: same as Excel file)')
    
    args = parser.parse_args()
    
    print("="*80)
    print("EVENT STUDY FROM EXCEL")
    print("="*80)
    print(f"Excel File: {args.excel_file}")
    print(f"Days Prior: {args.days_prior}")
    print(f"Days Post: {args.days_post}")
    print(f"Estimation Window: {args.estimation_window}")
    print(f"Estimation Gap: {args.estimation_gap}")
    if args.independent_variable:
        print(f"Independent Variable: {args.independent_variable}")
    else:
        print(f"Independent Variable: market (default)")
    print("="*80)
    print()
    
    # Initialize tester
    tester = EventStudyTester(
        days_prior=args.days_prior,
        days_post=args.days_post,
        estimation_window=args.estimation_window,
        estimation_gap=args.estimation_gap,
        independent_variable=args.independent_variable
    )
    
    # Run event study from Excel
    try:
        results = tester.run_event_study(
            excel_file=args.excel_file,
            excel_sheet=args.sheet,
            excel_ticker_col=args.ticker_col,
            excel_date_col=args.date_col
        )
        
        print("\n" + "="*80)
        print("EVENT STUDY RESULTS SUMMARY")
        print("="*80)
        print(results.to_string())
        
        # Plot and export
        print("\nGenerating plots...")
        tester.plot_results()
        
        print("\nExporting results...")
        if args.output_dir:
            tester.export_results(args.output_dir)
        else:
            tester.export_results()
        
        print("\n" + "="*80)
        print("Analysis complete!")
        print("="*80)
        print("Check event_study_results.png for visualizations")
        print("Check event_study_summary_*.csv for summary results")
        print("Check event_study_detailed_*.csv for detailed timeline data")
        
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

