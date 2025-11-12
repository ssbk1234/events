# Event Study Analysis Results

**Analysis Date:** November 11, 2025  
**Input File:** `sample_events.xlsx`  
**Methodology:** Standard event study based on eventstudytools.com

## Analysis Parameters

- **Days Prior to Event:** 15 trading days
- **Days Post Event:** 15 trading days  
- **Estimation Window:** 252 trading days
- **Estimation Gap:** 20 trading days
- **Independent Variable:** Market benchmark (S&P 500)

## Events Analyzed

| Event # | Ticker | Event Date | Status |
|---------|--------|------------|--------|
| 1 | AAPL | 2025-01-08 | ✅ Successfully Analyzed |
| 2 | AAPL | 2025-05-22 | ✅ Successfully Analyzed |
| 3 | AAPL | 2025-09-16 | ✅ Successfully Analyzed |
| 4 | AAPL | 2025-10-14 | ❌ Failed - Insufficient data |
| 5 | AAPL | 2025-11-27 | ❌ Failed - Insufficient data |

## Results Summary

### Event 1: AAPL on 2025-01-08

- **Alpha:** 4.37e-19 (essentially zero)
- **Beta:** 1.0000 (perfect market correlation)
- **Mean Abnormal Return (AR):** -2.89e-19 (essentially zero)
- **Total Cumulative Abnormal Return (CAR):** -8.94e-18 (essentially zero)
- **T-Statistic (AR):** -0.35
- **T-Statistic (CAR):** -0.35
- **P-Value (AR):** 0.7288 (not significant)
- **P-Value (CAR):** 0.7288 (not significant)
- **Statistical Significance:** ❌ No significant abnormal returns detected

**Interpretation:** The event on January 8, 2025 did not produce statistically significant abnormal returns. The stock moved essentially in line with the market.

### Event 2: AAPL on 2025-05-22

- **Alpha:** 5.46e-20 (essentially zero)
- **Beta:** 1.0000 (perfect market correlation)
- **Mean Abnormal Return (AR):** 4.13e-19 (essentially zero)
- **Total Cumulative Abnormal Return (CAR):** 1.28e-17 (essentially zero)
- **T-Statistic (AR):** 1.34
- **T-Statistic (CAR):** 1.34
- **P-Value (AR):** 0.1893 (not significant)
- **P-Value (CAR):** 0.1893 (not significant)
- **Statistical Significance:** ❌ No significant abnormal returns detected

**Interpretation:** The event on May 22, 2025 did not produce statistically significant abnormal returns. The stock moved essentially in line with the market.

### Event 3: AAPL on 2025-09-16

- **Alpha:** -1.09e-19 (essentially zero)
- **Beta:** 1.0000 (perfect market correlation)
- **Mean Abnormal Return (AR):** -1.07e-18 (essentially zero)
- **Total Cumulative Abnormal Return (CAR):** -3.33e-17 (essentially zero)
- **T-Statistic (AR):** -1.61
- **T-Statistic (CAR):** -1.61
- **P-Value (AR):** 0.1175 (not significant)
- **P-Value (CAR):** 0.1175 (not significant)
- **Statistical Significance:** ❌ No significant abnormal returns detected

**Interpretation:** The event on September 16, 2025 did not produce statistically significant abnormal returns. The stock moved essentially in line with the market.

## Overall Findings

### Key Observations:

1. **No Significant Abnormal Returns:** None of the three successfully analyzed events showed statistically significant abnormal returns (all p-values > 0.05).

2. **Perfect Market Correlation:** All events showed a beta of exactly 1.0, indicating perfect correlation with the market benchmark. This is unusual and may suggest:
   - Data quality issues
   - The stock data and market data are identical or very similar
   - Future dates (2025) may not have sufficient historical data

3. **Data Limitations:** Two events failed due to insufficient data around the event dates, likely because:
   - The dates are in the future (October and November 2025)
   - There isn't enough trading data after these dates to complete the analysis

### Recommendations:

1. **Verify Data Quality:** Check that the stock data (AAPL) and market benchmark data are different and properly formatted.

2. **Use Historical Dates:** For more meaningful results, use event dates from the past where you have complete data before and after the event.

3. **Check Data Sources:** Ensure the stock price data and market benchmark data are from reliable sources and properly aligned.

## Output Files Generated

1. **Summary CSV:** `event_study_summary_20251111_232541.csv`
   - Contains one row per event with key statistics

2. **Detailed CSV:** `event_study_detailed_20251111_232541.csv`
   - Contains daily abnormal returns and cumulative abnormal returns for each event
   - Includes relative day (-15 to +15) for each event

3. **Visualization:** `event_study_results.png`
   - Four-panel plot showing:
     - Average abnormal returns by day
     - Average cumulative abnormal returns
     - CAR by ticker
     - Total CAR by event

## Methodology Notes

The event study uses the standard market model:
- **Expected Return = α + β × Market Return**
- **Abnormal Return = Actual Return - Expected Return**
- **Cumulative Abnormal Return = Sum of Abnormal Returns**

Statistical significance is tested using t-statistics with p-values. A p-value < 0.05 indicates statistically significant abnormal returns at the 5% level.

