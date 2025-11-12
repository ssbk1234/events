#!/usr/bin/env python3
"""
Event Study Tester
Implements event study methodology to calculate abnormal returns around event dates.
Based on eventstudytools.com methodology.

Inputs:
- days_prior: Number of days before event to include in event window
- days_post: Number of days after event to include in event window
- tickers: List of stock tickers
- event_dates: List of event dates (YYYY-MM-DD format)
- market_benchmark: Market benchmark ticker (default: 'SPY' or use available market data)
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from scipy import stats
import warnings
import os
from typing import List, Dict, Tuple, Optional, Union
import matplotlib.pyplot as plt

warnings.filterwarnings('ignore')

class EventStudyTester:
    """Event Study Calculator implementing standard event study methodology"""
    
    def __init__(self, 
                 days_prior: int = 5,
                 days_post: int = 5,
                 estimation_window: int = 252,
                 estimation_gap: int = 20,
                 market_benchmark: str = None,
                 independent_variable: Union[str, List[str]] = None):
        """
        Initialize Event Study Tester
        
        Parameters:
        -----------
        days_prior : int
            Number of trading days before event to include in event window
        days_post : int
            Number of trading days after event to include in event window
        estimation_window : int
            Number of trading days to use for OLS estimation (default: 252)
        estimation_gap : int
            Number of trading days between end of estimation window and event date (default: 20)
            Estimation window ends (estimation_gap) days before event date
        market_benchmark : str
            Market benchmark ticker or file path to market data CSV (deprecated, use independent_variable)
        independent_variable : str or List[str], optional
            Independent variable(s) for OLS regression. Can be:
            - A ticker symbol (e.g., 'SPY', 'QQQ')
            - A file path to CSV data
            - A list of tickers/file paths for multivariate regression
            - None or 'market' for default market benchmark
            Default: None (uses market_benchmark or searches for market data)
        """
        self.days_prior = days_prior
        self.days_post = days_post
        self.estimation_window = estimation_window
        self.estimation_gap = estimation_gap
        self.market_benchmark = market_benchmark
        self.independent_variable = independent_variable
        self.event_window_size = days_prior + days_post + 1  # +1 for event day
        
        # Store loaded data
        self.stock_data = {}
        self.market_data = None
        self.independent_data = {}  # Store independent variable data
        self.events = []
        self.results = {}
        
    def load_stock_data(self, ticker: str, file_path: str = None) -> pd.DataFrame:
        """
        Load stock data from CSV file or download from yfinance
        
        Parameters:
        -----------
        ticker : str
            Stock ticker symbol
        file_path : str, optional
            Path to CSV file. If None, searches for ticker_data.csv in workspace
            
        Returns:
        --------
        pd.DataFrame
            Stock data with Date index and columns: Open, High, Low, Close, Volume
        """
        if file_path is None:
            # Search for existing data files
            workspace = "/Users/stevekim/Library/Mobile Documents/com~apple~CloudDocs/cursorai"
            possible_files = [
                f"{workspace}/{ticker.lower()}_data.csv",
                f"{workspace}/sp500_total_return_daily.csv",  # Fallback
            ]
            
            for file in possible_files:
                if os.path.exists(file):
                    file_path = file
                    break
        
        if file_path and os.path.exists(file_path):
            df = pd.read_csv(file_path)
        else:
            # Try to download from yfinance if available
            try:
                import yfinance as yf
                print(f"Downloading data for {ticker}...")
                stock = yf.Ticker(ticker)
                df = stock.history(period="max")
                df.reset_index(inplace=True)
                df.rename(columns={'Date': 'Date'}, inplace=True)
            except ImportError:
                raise ValueError(f"Data file not found for {ticker} and yfinance not available. "
                               f"Please provide a CSV file path.")
            except Exception as e:
                raise ValueError(f"Could not load data for {ticker}: {str(e)}")
        
        # Clean and prepare data
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'])
            df.set_index('Date', inplace=True)
        
        # Normalize timezone - make index naive to avoid timezone issues
        if isinstance(df.index, pd.DatetimeIndex) and df.index.tz is not None:
            df.index = df.index.tz_localize(None)
        
        # Ensure we have Close prices
        if 'Close' not in df.columns:
            raise ValueError(f"Data for {ticker} must have a 'Close' column")
        
        # Sort by date
        df.sort_index(inplace=True)
        
        # Calculate returns
        df['Return'] = df['Close'].pct_change()
        
        return df
    
    def load_market_data(self, file_path: str = None) -> pd.DataFrame:
        """Load market benchmark data"""
        if self.market_benchmark:
            return self.load_stock_data(self.market_benchmark, file_path)
        
        # Try to find market data file
        workspace = "/Users/stevekim/Library/Mobile Documents/com~apple~CloudDocs/cursorai"
        market_files = [
            f"{workspace}/sp500_total_return_daily.csv",
            f"{workspace}/nasdaq100_qqq_data.csv",
        ]
        
        for file in market_files:
                    if os.path.exists(file):
                        df = pd.read_csv(file)
                        if 'Date' in df.columns:
                            df['Date'] = pd.to_datetime(df['Date'])
                            df.set_index('Date', inplace=True)
                        # Normalize timezone - make index naive
                        if isinstance(df.index, pd.DatetimeIndex) and df.index.tz is not None:
                            df.index = df.index.tz_localize(None)
                        if 'Close' in df.columns:
                            df['Return'] = df['Close'].pct_change()
                            df.sort_index(inplace=True)
                            print(f"Loaded market data from {file}")
                            return df
        
        raise ValueError("Could not find market benchmark data. Please provide market data file.")
    
    def load_independent_variables(self) -> pd.DataFrame:
        """
        Load independent variable(s) for OLS regression
        
        Returns:
        --------
        pd.DataFrame
            Independent variable returns with Date index
        """
        # Determine which independent variable(s) to use
        ind_vars = self.independent_variable
        
        # Use market_benchmark if independent_variable not specified (backward compatibility)
        if ind_vars is None:
            if self.market_benchmark:
                ind_vars = self.market_benchmark
            else:
                ind_vars = 'market'  # Default to market
        
        # Handle single variable or list
        if isinstance(ind_vars, str):
            ind_vars = [ind_vars]
        
        # Load each independent variable
        independent_data = {}
        for var in ind_vars:
            var_key = 'market' if (var is None or (isinstance(var, str) and var.lower() == 'market')) else var
            
            if var_key == 'market':
                # Use default market data
                if 'market' not in self.independent_data:
                    self.independent_data['market'] = self.load_market_data()
                independent_data['market'] = self.independent_data['market']['Return']
            else:
                # Load as ticker or file path
                if var_key not in self.independent_data:
                    # Check if it's a file path
                    if os.path.exists(var_key):
                        df = pd.read_csv(var_key)
                        if 'Date' in df.columns:
                            df['Date'] = pd.to_datetime(df['Date'])
                            df.set_index('Date', inplace=True)
                        if 'Close' in df.columns:
                            df['Return'] = df['Close'].pct_change()
                            df.sort_index(inplace=True)
                        else:
                            raise ValueError(f"File {var_key} must have a 'Close' column")
                        self.independent_data[var_key] = df
                    else:
                        # Treat as ticker
                        self.independent_data[var_key] = self.load_stock_data(var_key)
                
                independent_data[var_key] = self.independent_data[var_key]['Return']
        
        # Combine into DataFrame
        return pd.DataFrame(independent_data)
    
    def calculate_ols_regression(self, dependent_var: pd.Series, 
                                 independent_vars: pd.DataFrame) -> Tuple[float, np.ndarray]:
        """
        Calculate OLS regression parameters (alpha and betas) using least squares
        
        Parameters:
        -----------
        dependent_var : pd.Series
            Dependent variable (stock returns) during estimation window
        independent_vars : pd.DataFrame
            Independent variable(s) during estimation window (columns are variables)
            
        Returns:
        --------
        Tuple[float, np.ndarray]
            (alpha/intercept, betas) coefficients. If single independent variable, 
            returns (alpha, beta) as tuple. For multiple, returns (alpha, array of betas)
        """
        # Align data
        data = pd.concat([dependent_var, independent_vars], axis=1).dropna()
        if len(data) < 30:  # Need minimum observations
            if len(independent_vars.columns) == 1:
                return 0.0, 1.0
            else:
                return 0.0, np.ones(len(independent_vars.columns))
        
        y = data.iloc[:, 0].values
        X = data.iloc[:, 1:].values
        
        # Add intercept term
        X_with_intercept = np.column_stack([np.ones(len(X)), X])
        
        # OLS: y = alpha + beta1*X1 + beta2*X2 + ... + epsilon
        # Solve: (X'X)^(-1)X'y
        try:
            beta_hat = np.linalg.lstsq(X_with_intercept, y, rcond=None)[0]
            alpha = beta_hat[0]
            betas = beta_hat[1:]
            
            # For backward compatibility with single variable case
            if len(betas) == 1:
                return float(alpha), float(betas[0])
            else:
                return float(alpha), betas
        except np.linalg.LinAlgError:
            # Fallback if singular matrix
            if len(independent_vars.columns) == 1:
                return 0.0, 1.0
            else:
                return 0.0, np.ones(len(independent_vars.columns))
    
    def calculate_market_model(self, stock_returns: pd.Series, 
                              market_returns: pd.Series) -> Tuple[float, float]:
        """
        Calculate market model parameters (alpha and beta) using OLS regression
        Legacy method for backward compatibility - uses calculate_ols_regression internally
        
        Parameters:
        -----------
        stock_returns : pd.Series
            Stock returns during estimation window
        market_returns : pd.Series
            Market returns during estimation window
            
        Returns:
        --------
        Tuple[float, float]
            (alpha, beta) coefficients
        """
        market_df = pd.DataFrame({'market': market_returns})
        alpha, beta = self.calculate_ols_regression(stock_returns, market_df)
        return alpha, beta
    
    def get_trading_days(self, start_date: datetime, end_date: datetime, 
                        date_index: pd.DatetimeIndex) -> List[datetime]:
        """Get trading days between start and end dates"""
        mask = (date_index >= start_date) & (date_index <= end_date)
        trading_days = date_index[mask].tolist()
        return trading_days
    
    def process_event(self, ticker: str, event_date: str, independent_variable: str = None) -> Dict:
        """
        Process a single event for a ticker
        
        Parameters:
        -----------
        ticker : str
            Stock ticker
        event_date : str
            Event date in YYYY-MM-DD format
        independent_variable : str, optional
            Override independent variable for this specific event. 
            If None, uses class default independent_variable
            
        Returns:
        --------
        Dict
            Event study results
        """
        # Store original independent_variable
        original_ind_var = self.independent_variable
        
        # Temporarily override for this event if provided
        if independent_variable is not None:
            self.independent_variable = independent_variable
        
        try:
            # Load data if not already loaded
            if ticker not in self.stock_data:
                self.stock_data[ticker] = self.load_stock_data(ticker)
            
            stock_df = self.stock_data[ticker]
            
            # Load independent variable(s)
            independent_vars_df = self.load_independent_variables()
            
            # Parse event date
            try:
                event_date_dt = pd.to_datetime(event_date)
            except:
                raise ValueError(f"Invalid event date format: {event_date}. Use YYYY-MM-DD")
            
            # Get trading days around event
            all_trading_days = stock_df.index
            
            # Ensure index is timezone-naive
            if isinstance(all_trading_days, pd.DatetimeIndex) and all_trading_days.tz is not None:
                all_trading_days = all_trading_days.tz_localize(None)
                stock_df.index = all_trading_days
            
            # Ensure event_date is naive timestamp
            event_date_dt = pd.Timestamp(event_date_dt)
            if event_date_dt.tz is not None:
                event_date_dt = event_date_dt.tz_localize(None)
            
            # Find closest trading day to event date using searchsorted
            if len(all_trading_days) == 0:
                return {
                    'ticker': ticker,
                    'event_date': event_date,
                    'error': f'No trading days available for {ticker}',
                    'success': False
                }
            
            # Use searchsorted for binary search (much faster)
            all_trading_days_naive = pd.DatetimeIndex([pd.Timestamp(t).tz_localize(None) if pd.Timestamp(t).tz else pd.Timestamp(t) for t in all_trading_days])
            idx = all_trading_days_naive.searchsorted(event_date_dt)
            
            # Get the closest date (check idx and idx-1)
            if idx == 0:
                idx_pos = 0
            elif idx == len(all_trading_days_naive):
                idx_pos = len(all_trading_days_naive) - 1
            else:
                # Compare distance to idx-1 and idx
                dist_prev = abs((all_trading_days_naive[idx-1] - event_date_dt).total_seconds())
                dist_curr = abs((all_trading_days_naive[idx] - event_date_dt).total_seconds())
                idx_pos = idx - 1 if dist_prev < dist_curr else idx
            
            event_trading_day = all_trading_days[idx_pos]
            
            # Define windows
            # Estimation window: [estimation_start, event_window_start)
            # Event window: [event_window_start, event_window_end]
            event_window_start_idx = all_trading_days.get_indexer([event_trading_day], method='nearest')[0] - self.days_prior
            event_window_end_idx = all_trading_days.get_indexer([event_trading_day], method='nearest')[0] + self.days_post
            
            if event_window_start_idx < 0 or event_window_end_idx >= len(all_trading_days):
                return {
                    'ticker': ticker,
                    'event_date': event_date,
                    'error': 'Insufficient data around event date',
                    'success': False
                }
            
            # Estimation window: ends estimation_gap days before event date, spans estimation_window days
            event_day_idx = all_trading_days.get_indexer([event_trading_day], method='nearest')[0]
            estimation_end_idx = event_day_idx - self.estimation_gap  # End estimation_gap days before event
            estimation_start_idx = max(0, estimation_end_idx - self.estimation_window + 1)  # Span estimation_window days
            
            if estimation_end_idx <= estimation_start_idx or estimation_end_idx < 0:
                return {
                    'ticker': ticker,
                    'event_date': event_date,
                    'error': 'Insufficient data for estimation window',
                    'success': False
                }
            
            # Get data for estimation window
            est_start_date = all_trading_days[estimation_start_idx]
            est_end_date = all_trading_days[estimation_end_idx]
            
            stock_est_returns = stock_df.loc[est_start_date:est_end_date, 'Return'].dropna()
            
            # Align independent variable returns
            independent_est_returns = independent_vars_df.reindex(stock_est_returns.index).dropna()
            stock_est_returns = stock_est_returns.reindex(independent_est_returns.index).dropna()
            independent_est_returns = independent_est_returns.reindex(stock_est_returns.index)
            
            if len(stock_est_returns) < 30:
                return {
                    'ticker': ticker,
                    'event_date': event_date,
                    'error': 'Insufficient overlapping data for estimation',
                    'success': False
                }
            
            # Calculate OLS regression
            alpha, betas = self.calculate_ols_regression(stock_est_returns, independent_est_returns)
            
            # Handle single vs multiple independent variables
            if isinstance(betas, (int, float, np.integer, np.floating)):
                beta = float(betas)
                is_multivariate = False
            else:
                is_multivariate = True
                betas = np.array(betas)
            
            # Event window data
            event_window_start = all_trading_days[event_window_start_idx]
            event_window_end = all_trading_days[event_window_end_idx]
            
            stock_event_returns = stock_df.loc[event_window_start:event_window_end, 'Return']
            independent_event_returns = independent_vars_df.reindex(stock_event_returns.index).fillna(0)
            
            # Calculate expected returns and abnormal returns
            if is_multivariate:
                # Multiple independent variables: alpha + beta1*X1 + beta2*X2 + ...
                expected_returns = alpha + np.sum(independent_event_returns.values * betas, axis=1)
            else:
                # Single independent variable: alpha + beta * X
                expected_returns = alpha + beta * independent_event_returns.iloc[:, 0].values
            
            abnormal_returns = stock_event_returns.values - expected_returns
            
            # Create event timeline (relative days)
            event_day_idx = event_window_start_idx + self.days_prior
            relative_days = []
            for i in range(len(abnormal_returns)):
                day_idx = event_window_start_idx + i
                relative_days.append(day_idx - event_day_idx)
            
            # Calculate Cumulative Abnormal Return (CAR)
            car = np.cumsum(abnormal_returns)
            
            # Calculate statistics
            ar_mean = np.mean(abnormal_returns)
            ar_std = np.std(abnormal_returns, ddof=1)
            car_total = car[-1]
            
            # Test statistics
            # Standardized AR
            if ar_std > 0:
                standardized_ar = abnormal_returns / ar_std
                t_stat_ar = np.mean(standardized_ar) / (1.0 / np.sqrt(len(abnormal_returns)))
            else:
                t_stat_ar = 0.0
            
            # CAR test statistic
            if ar_std > 0:
                t_stat_car = car_total / (ar_std * np.sqrt(len(abnormal_returns)))
            else:
                t_stat_car = 0.0
            
            # P-values
            p_value_ar = 2 * (1 - stats.t.cdf(abs(t_stat_ar), len(abnormal_returns) - 1))
            p_value_car = 2 * (1 - stats.t.cdf(abs(t_stat_car), len(abnormal_returns) - 1))
            
            # Prepare beta information for result
            if is_multivariate:
                beta_result = betas.tolist()
                beta_names = list(independent_est_returns.columns)
            else:
                beta_result = beta
                beta_names = [list(independent_est_returns.columns)[0] if len(independent_est_returns.columns) > 0 else 'indep_var']
            
            result = {
                'ticker': ticker,
                'event_date': event_date,
                'event_trading_day': event_trading_day.strftime('%Y-%m-%d'),
                'alpha': alpha,
                'beta': beta_result,  # Single value or list
                'beta_names': beta_names,  # Names of independent variables
                'independent_variables': self.independent_variable if self.independent_variable else 'market',
                'estimation_window_start': est_start_date.strftime('%Y-%m-%d'),
                'estimation_window_end': est_end_date.strftime('%Y-%m-%d'),
                'estimation_window_days': len(stock_est_returns),
                'event_window_start': event_window_start.strftime('%Y-%m-%d'),
                'event_window_end': event_window_end.strftime('%Y-%m-%d'),
                'relative_days': relative_days,
                'abnormal_returns': abnormal_returns.tolist(),
                'cumulative_abnormal_returns': car.tolist(),
                'mean_ar': ar_mean,
                'std_ar': ar_std,
                'total_car': car_total,
                't_stat_ar': t_stat_ar,
                't_stat_car': t_stat_car,
                'p_value_ar': p_value_ar,
                'p_value_car': p_value_car,
                'significant_ar': p_value_ar < 0.05,
                'significant_car': p_value_car < 0.05,
                'success': True
            }
            
        finally:
            # Restore original independent_variable
            self.independent_variable = original_ind_var
        
        return result
    
    @staticmethod
    def load_events_from_excel_advanced(file_path: str, sheet_name: str = 0) -> Dict:
        """
        Load event data from Excel file with configuration and per-event benchmarks
        
        Expected format:
        Row 0: ['Days to Analyze', 'Pre Event', <days_prior>]
        Row 1: [NaN, 'Post Event', <days_post>]
        Row 2: [NaN, NaN, NaN] (optional empty row)
        Row 3: ['Ticker', 'Event_Date', 'Benchmark']
        Row 4+: Data rows
        
        Parameters:
        -----------
        file_path : str
            Path to Excel file (.xlsx or .xls)
        sheet_name : str or int, default 0
            Sheet name or index to read from
            
        Returns:
        --------
        Dict with keys: 'days_prior', 'days_post', 'tickers', 'event_dates', 'benchmarks'
        """
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
        except ImportError:
            raise ImportError("Reading Excel files requires openpyxl or xlrd. "
                            "Install with: pip install openpyxl")
        except Exception as e:
            raise ValueError(f"Could not read Excel file {file_path}: {str(e)}")
        
        # Find header row (row containing 'Ticker' and 'Event_Date')
        header_row_idx = None
        for i, row in df.iterrows():
            row_vals = [str(val).strip() if pd.notna(val) else '' for val in row]
            if 'Ticker' in row_vals and 'Event_Date' in row_vals:
                header_row_idx = i
                break
        
        if header_row_idx is None:
            raise ValueError("Could not find header row with 'Ticker' and 'Event_Date' columns")
        
        # Read configuration from rows 0-1
        days_prior = None
        days_post = None
        try:
            # Row 0: ['Days to Analyze', 'Pre Event', <value>]
            if pd.notna(df.iloc[0, 2]):
                days_prior = int(float(df.iloc[0, 2]))
            
            # Row 1: [NaN, 'Post Event', <value>]
            if len(df) > 1 and pd.notna(df.iloc[1, 2]):
                days_post = int(float(df.iloc[1, 2]))
        except:
            pass  # Configuration rows optional
        
        # Get column indices from header row
        header_row = [str(val).strip() if pd.notna(val) else '' for val in df.iloc[header_row_idx]]
        ticker_col_idx = header_row.index('Ticker') if 'Ticker' in header_row else None
        date_col_idx = header_row.index('Event_Date') if 'Event_Date' in header_row else None
        benchmark_col_idx = header_row.index('Benchmark') if 'Benchmark' in header_row else None
        
        if ticker_col_idx is None or date_col_idx is None:
            raise ValueError("Required columns 'Ticker' and 'Event_Date' not found")
        
        # Extract data rows (starting after header)
        tickers = []
        event_dates = []
        benchmarks = []
        
        for i in range(header_row_idx + 1, len(df)):
            row = df.iloc[i]
            ticker_val = row[ticker_col_idx]
            date_val = row[date_col_idx]
            benchmark_val = row[benchmark_col_idx] if benchmark_col_idx is not None else None
            
            # Skip empty rows
            if pd.isna(ticker_val) or pd.isna(date_val):
                continue
            
            # Process ticker
            ticker = str(ticker_val).strip().upper()
            
            # Process date
            try:
                date_dt = pd.to_datetime(date_val)
                date_str = date_dt.strftime('%Y-%m-%d')
            except:
                date_str = str(date_val).strip()
            
            # Process benchmark
            benchmark = None
            if benchmark_col_idx is not None and pd.notna(benchmark_val):
                benchmark = str(benchmark_val).strip()
                if benchmark.upper() == 'NAN' or benchmark == '':
                    benchmark = None
            
            tickers.append(ticker)
            event_dates.append(date_str)
            benchmarks.append(benchmark)
        
        if len(tickers) == 0:
            raise ValueError("No valid events found in Excel file")
        
        result = {
            'tickers': tickers,
            'event_dates': event_dates,
            'benchmarks': benchmarks,
            'days_prior': days_prior,
            'days_post': days_post
        }
        
        print(f"Loaded {len(tickers)} events from Excel file: {file_path}")
        if days_prior is not None:
            print(f"  Configuration: {days_prior} days prior, {days_post} days post")
        if any(benchmarks):
            print(f"  Per-event benchmarks detected: {sum(1 for b in benchmarks if b)} events have benchmarks")
        
        return result
    
    @staticmethod
    def load_events_from_excel(file_path: str, sheet_name: str = 0, 
                               ticker_col: str = 'Ticker', 
                               date_col: str = 'Event_Date') -> Tuple[List[str], List[str]]:
        """
        Load event data from Excel file
        
        Parameters:
        -----------
        file_path : str
            Path to Excel file (.xlsx or .xls)
        sheet_name : str or int, default 0
            Sheet name or index to read from
        ticker_col : str, default 'Ticker'
            Column name containing ticker symbols
        date_col : str, default 'Event_Date'
            Column name containing event dates
            
        Returns:
        --------
        Tuple[List[str], List[str]]
            (tickers, event_dates) tuple
        """
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
        except ImportError:
            raise ImportError("Reading Excel files requires openpyxl or xlrd. "
                            "Install with: pip install openpyxl")
        except Exception as e:
            raise ValueError(f"Could not read Excel file {file_path}: {str(e)}")
        
        # Check for required columns
        if ticker_col not in df.columns:
            raise ValueError(f"Column '{ticker_col}' not found in Excel file. "
                           f"Available columns: {list(df.columns)}")
        if date_col not in df.columns:
            raise ValueError(f"Column '{date_col}' not found in Excel file. "
                           f"Available columns: {list(df.columns)}")
        
        # Extract tickers and dates
        tickers = df[ticker_col].astype(str).str.strip().str.upper().tolist()
        
        # Convert dates to YYYY-MM-DD format
        event_dates = []
        for date_val in df[date_col]:
            if pd.isna(date_val):
                continue
            # Try to parse as date
            try:
                date_dt = pd.to_datetime(date_val)
                event_dates.append(date_dt.strftime('%Y-%m-%d'))
            except:
                # Try to use as string
                event_dates.append(str(date_val).strip())
        
        # Filter out rows with missing data
        valid_indices = [i for i, (t, d) in enumerate(zip(tickers, event_dates)) 
                        if pd.notna(t) and pd.notna(d) and t != 'NAN' and d != 'NAN']
        tickers = [tickers[i] for i in valid_indices]
        event_dates = [event_dates[i] for i in valid_indices]
        
        if len(tickers) == 0:
            raise ValueError("No valid events found in Excel file")
        
        print(f"Loaded {len(tickers)} events from Excel file: {file_path}")
        
        return tickers, event_dates
    
    def run_event_study(self, tickers: List[str] = None, 
                       event_dates: List[str] = None,
                       benchmarks: List[str] = None,
                       excel_file: str = None,
                       excel_sheet: str = 0,
                       excel_ticker_col: str = 'Ticker',
                       excel_date_col: str = 'Event_Date',
                       use_advanced_format: bool = True) -> pd.DataFrame:
        """
        Run event study for multiple tickers and event dates
        
        Parameters:
        -----------
        tickers : List[str], optional
            List of stock tickers (required if excel_file not provided)
        event_dates : List[str], optional
            List of event dates in YYYY-MM-DD format (required if excel_file not provided)
        benchmarks : List[str], optional
            List of independent variables (benchmarks) for each event. 
            If None, uses class default independent_variable
        excel_file : str, optional
            Path to Excel file containing event data. If provided, tickers and event_dates 
            will be loaded from the file
        excel_sheet : str or int, default 0
            Sheet name or index in Excel file to read from
        excel_ticker_col : str, default 'Ticker'
            Column name in Excel file containing ticker symbols
        excel_date_col : str, default 'Event_Date'
            Column name in Excel file containing event dates
        use_advanced_format : bool, default True
            If True, tries to use advanced format with configuration and per-event benchmarks
            
        Returns:
        --------
        pd.DataFrame
            Results dataframe with all event study metrics
        """
        # Load from Excel if provided
        if excel_file is not None:
            if use_advanced_format:
                try:
                    # Try advanced format first
                    excel_data = self.load_events_from_excel_advanced(excel_file, excel_sheet)
                    tickers = excel_data['tickers']
                    event_dates = excel_data['event_dates']
                    benchmarks = excel_data['benchmarks']
                    
                    # Override configuration if provided in Excel
                    if excel_data['days_prior'] is not None:
                        self.days_prior = excel_data['days_prior']
                        print(f"Using {self.days_prior} days prior from Excel file")
                    if excel_data['days_post'] is not None:
                        self.days_post = excel_data['days_post']
                        print(f"Using {self.days_post} days post from Excel file")
                except Exception as e:
                    # Fall back to simple format
                    print(f"Advanced format failed: {e}, trying simple format...")
                    tickers, event_dates = self.load_events_from_excel(
                        excel_file, excel_sheet, excel_ticker_col, excel_date_col
                    )
                    benchmarks = None
            else:
                tickers, event_dates = self.load_events_from_excel(
                    excel_file, excel_sheet, excel_ticker_col, excel_date_col
                )
                benchmarks = None
        
        # Validate inputs
        if tickers is None or event_dates is None:
            raise ValueError("Must provide either (tickers, event_dates) or excel_file")
        
        if len(tickers) != len(event_dates):
            raise ValueError("Number of tickers must match number of event dates")
        
        # Validate benchmarks if provided
        if benchmarks is not None:
            if len(benchmarks) != len(tickers):
                raise ValueError("Number of benchmarks must match number of events")
        else:
            benchmarks = [None] * len(tickers)
        
        results = []
        
        for i, (ticker, event_date) in enumerate(zip(tickers, event_dates)):
            benchmark = benchmarks[i] if i < len(benchmarks) else None
            print(f"Processing event: {ticker} on {event_date}" + 
                  (f" (benchmark: {benchmark})" if benchmark else "") + "...")
            result = self.process_event(ticker, event_date, independent_variable=benchmark)
            results.append(result)
        
        # Create summary dataframe
        summary_data = []
        detailed_data = []
        
        for result in results:
            if result['success']:
                # Format beta for display
                beta_display = result['beta']
                if isinstance(beta_display, list):
                    beta_display = ', '.join([f'{b:.4f}' for b in beta_display])
                else:
                    beta_display = f'{beta_display:.4f}'
                
                summary_data.append({
                    'Ticker': result['ticker'],
                    'Event_Date': result['event_date'],
                    'Event_Trading_Day': result['event_trading_day'],
                    'Independent_Variable(s)': result.get('independent_variables', 'market'),
                    'Alpha': result['alpha'],
                    'Beta(s)': beta_display,
                    'Beta_Names': ', '.join(result.get('beta_names', [''])),
                    'Mean_AR': result['mean_ar'],
                    'Total_CAR': result['total_car'],
                    'T_Stat_AR': result['t_stat_ar'],
                    'T_Stat_CAR': result['t_stat_car'],
                    'P_Value_AR': result['p_value_ar'],
                    'P_Value_CAR': result['p_value_car'],
                    'Significant_AR': result['significant_ar'],
                    'Significant_CAR': result['significant_car']
                })
                
                # Detailed timeline data
                for rel_day, ar, car in zip(result['relative_days'], 
                                           result['abnormal_returns'],
                                           result['cumulative_abnormal_returns']):
                    detailed_data.append({
                        'Ticker': result['ticker'],
                        'Event_Date': result['event_date'],
                        'Relative_Day': rel_day,
                        'Abnormal_Return': ar,
                        'Cumulative_Abnormal_Return': car
                    })
            else:
                summary_data.append({
                    'Ticker': result['ticker'],
                    'Event_Date': result['event_date'],
                    'Error': result.get('error', 'Unknown error'),
                    'Success': False
                })
        
        self.results['summary'] = pd.DataFrame(summary_data)
        self.results['detailed'] = pd.DataFrame(detailed_data)
        
        return self.results['summary']
    
    def plot_results(self, save_path: str = None):
        """Plot event study results"""
        if 'detailed' not in self.results or len(self.results['detailed']) == 0:
            print("No results to plot. Run event study first.")
            return
        
        detailed = self.results['detailed']
        
        # Plot 1: Average Abnormal Returns by Day
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Average AR by relative day
        avg_ar_by_day = detailed.groupby('Relative_Day')['Abnormal_Return'].mean()
        axes[0, 0].bar(avg_ar_by_day.index, avg_ar_by_day.values, alpha=0.7)
        axes[0, 0].axhline(y=0, color='r', linestyle='--', linewidth=1)
        axes[0, 0].axvline(x=0, color='k', linestyle='-', linewidth=2, label='Event Day')
        axes[0, 0].set_xlabel('Relative Day (0 = Event Day)')
        axes[0, 0].set_ylabel('Average Abnormal Return')
        axes[0, 0].set_title('Average Abnormal Returns by Day')
        axes[0, 0].grid(True, alpha=0.3)
        axes[0, 0].legend()
        
        # Average CAR by relative day
        avg_car_by_day = detailed.groupby('Relative_Day')['Cumulative_Abnormal_Return'].mean()
        axes[0, 1].plot(avg_car_by_day.index, avg_car_by_day.values, marker='o', linewidth=2)
        axes[0, 1].axhline(y=0, color='r', linestyle='--', linewidth=1)
        axes[0, 1].axvline(x=0, color='k', linestyle='-', linewidth=2, label='Event Day')
        axes[0, 1].set_xlabel('Relative Day (0 = Event Day)')
        axes[0, 1].set_ylabel('Average Cumulative Abnormal Return')
        axes[0, 1].set_title('Average Cumulative Abnormal Returns')
        axes[0, 1].grid(True, alpha=0.3)
        axes[0, 1].legend()
        
        # CAR by ticker
        for ticker in detailed['Ticker'].unique():
            ticker_data = detailed[detailed['Ticker'] == ticker]
            ticker_car = ticker_data.groupby('Relative_Day')['Cumulative_Abnormal_Return'].first()
            axes[1, 0].plot(ticker_car.index, ticker_car.values, marker='o', label=ticker, alpha=0.7)
        
        axes[1, 0].axhline(y=0, color='r', linestyle='--', linewidth=1)
        axes[1, 0].axvline(x=0, color='k', linestyle='-', linewidth=2)
        axes[1, 0].set_xlabel('Relative Day (0 = Event Day)')
        axes[1, 0].set_ylabel('Cumulative Abnormal Return')
        axes[1, 0].set_title('CAR by Ticker')
        axes[1, 0].grid(True, alpha=0.3)
        axes[1, 0].legend()
        
        # Summary statistics
        if 'summary' in self.results and len(self.results['summary']) > 0:
            summary = self.results['summary']
            if 'Total_CAR' in summary.columns:
                axes[1, 1].barh(range(len(summary)), summary['Total_CAR'].values, alpha=0.7)
                axes[1, 1].axvline(x=0, color='r', linestyle='--', linewidth=1)
                axes[1, 1].set_yticks(range(len(summary)))
                axes[1, 1].set_yticklabels([f"{row['Ticker']} ({row['Event_Date']})" 
                                           for _, row in summary.iterrows()], fontsize=8)
                axes[1, 1].set_xlabel('Total Cumulative Abnormal Return')
                axes[1, 1].set_title('Total CAR by Event')
                axes[1, 1].grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Plot saved to {save_path}")
        else:
            plt.savefig('event_study_results.png', dpi=300, bbox_inches='tight')
            print("Plot saved to event_study_results.png")
        
        plt.close()
    
    def export_results(self, output_dir: str = None):
        """Export results to CSV files"""
        if output_dir is None:
            output_dir = "/Users/stevekim/Library/Mobile Documents/com~apple~CloudDocs/cursorai"
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if 'summary' in self.results:
            summary_path = os.path.join(output_dir, f'event_study_summary_{timestamp}.csv')
            self.results['summary'].to_csv(summary_path, index=False)
            print(f"Summary results saved to {summary_path}")
        
        if 'detailed' in self.results and len(self.results['detailed']) > 0:
            detailed_path = os.path.join(output_dir, f'event_study_detailed_{timestamp}.csv')
            self.results['detailed'].to_csv(detailed_path, index=False)
            print(f"Detailed results saved to {detailed_path}")


def main():
    """Example usage"""
    # Initialize event study tester
    tester = EventStudyTester(
        days_prior=5,
        days_post=5,
        estimation_window=250
    )
    
    # Example: Test with sample events
    # Replace with your actual tickers and event dates
    tickers = ['AAPL', 'MSFT']
    event_dates = ['2020-01-15', '2020-03-15']
    
    print("Running event study...")
    results = tester.run_event_study(tickers, event_dates)
    
    print("\n" + "="*80)
    print("EVENT STUDY RESULTS")
    print("="*80)
    print(results.to_string())
    
    # Plot results
    tester.plot_results()
    
    # Export results
    tester.export_results()
    
    print("\nEvent study complete!")


if __name__ == "__main__":
    main()

