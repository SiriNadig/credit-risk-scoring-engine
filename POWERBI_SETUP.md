# Power BI Setup Guide for Credit Risk Scoring Dashboard

This guide will help you set up Power BI to connect to the PostgreSQL database and create a live dashboard for credit risk scoring results.

## Prerequisites

- Power BI Desktop (free download from Microsoft)
- PostgreSQL database running with the `loan_predictions` table
- Network access to the PostgreSQL server

## Step 1: Install PostgreSQL Connector

1. Open Power BI Desktop
2. Go to **File** → **Options and settings** → **Options**
3. Select **Preview features**
4. Enable **PostgreSQL database (Beta)**
5. Restart Power BI Desktop

## Step 2: Connect to PostgreSQL Database

1. Click **Get data** in Power BI Desktop
2. Search for **PostgreSQL database**
3. Click **Connect**
4. Enter your database connection details:
   - **Server**: `localhost` (or your PostgreSQL host)
   - **Database**: `credit_risk_db`
   - **Data Connectivity mode**: Select **Import** for live refresh
5. Click **OK**
6. Enter your username and password when prompted
7. Select the `loan_predictions` table
8. Click **Load**

## Step 3: Create Dashboard Visualizations

### 1. Decision Counts Bar Chart
- **Visualization**: Bar chart
- **Fields**:
  - Axis: `decision`
  - Values: `Count of id`
- **Title**: "Loan Decisions (Approved vs Rejected)"
- **Colors**: Green for "Approved", Red for "Rejected"

### 2. Purpose-wise Loan Decisions Pie Chart
- **Visualization**: Pie chart
- **Fields**:
  - Legend: `purpose`
  - Values: `Count of id`
- **Title**: "Loan Decisions by Purpose"

### 3. Risk Score Distribution Histogram
- **Visualization**: Histogram
- **Fields**:
  - Values: `predicted_risk`
- **Title**: "Distribution of Predicted Risk Scores"
- **Bins**: 20 (adjust as needed)

### 4. Recent Predictions Table
- **Visualization**: Table
- **Fields**:
  - `timestamp`
  - `loan_amnt`
  - `annual_inc`
  - `purpose`
  - `predicted_risk`
  - `decision`
- **Title**: "Recent Loan Predictions"
- **Sort by**: `timestamp` (descending)

### 5. Approval Rate Gauge
- **Visualization**: Gauge
- **Fields**:
  - Values: `Count of id` where `decision = "Approved"` / `Count of id`
- **Title**: "Overall Approval Rate"
- **Target**: 0.7 (70%)

### 6. Risk Score by Purpose
- **Visualization**: Clustered column chart
- **Fields**:
  - Axis: `purpose`
  - Values: `Average of predicted_risk`
- **Title**: "Average Risk Score by Loan Purpose"

## Step 4: Set Up Auto-Refresh

1. Go to **Home** → **Refresh**
2. Click **Refresh** to test the connection
3. To set up automatic refresh:
   - Go to **File** → **Options and settings** → **Options**
   - Select **Data Load**
   - Set **Refresh frequency** to 15 minutes
   - Enable **Refresh automatically**

## Step 5: Create Calculated Measures

### Approval Rate Measure
```dax
Approval Rate = 
DIVIDE(
    CALCULATE(COUNT(loan_predictions[id]), loan_predictions[decision] = "Approved"),
    COUNT(loan_predictions[id]),
    0
)
```

### Average Risk Score Measure
```dax
Average Risk Score = 
AVERAGE(loan_predictions[predicted_risk])
```

### High Risk Loans Count
```dax
High Risk Loans = 
CALCULATE(
    COUNT(loan_predictions[id]),
    loan_predictions[predicted_risk] > 0.7
)
```

## Step 6: Dashboard Layout

### Recommended Layout:
```
┌─────────────────────────────────────────────────────────────┐
│                    Credit Risk Scoring Dashboard            │
├─────────────────────────────────────────────────────────────┤
│ [Approval Rate Gauge]  [Decision Counts]  [Risk Distribution]│
├─────────────────────────────────────────────────────────────┤
│ [Purpose-wise Decisions]  [Risk by Purpose]                 │
├─────────────────────────────────────────────────────────────┤
│                    Recent Predictions Table                 │
└─────────────────────────────────────────────────────────────┘
```

## Step 7: Publishing to Power BI Service

1. Click **Publish** in Power BI Desktop
2. Select your Power BI workspace
3. Click **Publish**
4. In Power BI Service:
   - Go to **Settings** → **Data source credentials**
   - Configure the PostgreSQL connection
   - Set up refresh schedule (every 15 minutes)

## Step 8: Advanced Features

### Conditional Formatting
- Apply conditional formatting to risk scores:
  - Green: < 0.3
  - Yellow: 0.3 - 0.7
  - Red: > 0.7

### Filters
- Add filters for:
  - Date range (timestamp)
  - Loan purpose
  - Decision status
  - Risk score range

### Drill-through
- Create drill-through pages for detailed analysis
- Allow users to click on any visualization to see detailed records

## Troubleshooting

### Connection Issues
1. **Error**: "Unable to connect to database"
   - Verify PostgreSQL is running
   - Check firewall settings
   - Verify connection credentials

2. **Error**: "Table not found"
   - Ensure the `loan_predictions` table exists
   - Check table permissions

### Refresh Issues
1. **Error**: "Refresh failed"
   - Check database connectivity
   - Verify credentials in Power BI Service
   - Check for data type mismatches

### Performance Issues
1. **Slow loading**
   - Add database indexes (already included in setup)
   - Consider data partitioning by date
   - Limit historical data if needed

## SQL Queries for Verification

### Check Recent Predictions
```sql
SELECT 
    timestamp,
    loan_amnt,
    purpose,
    predicted_risk,
    decision
FROM loan_predictions 
ORDER BY timestamp DESC 
LIMIT 10;
```

### Approval Rate by Purpose
```sql
SELECT 
    purpose,
    COUNT(*) as total_loans,
    SUM(CASE WHEN decision = 'Approved' THEN 1 ELSE 0 END) as approved,
    ROUND(
        SUM(CASE WHEN decision = 'Approved' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 
        2
    ) as approval_rate
FROM loan_predictions 
GROUP BY purpose 
ORDER BY approval_rate DESC;
```

### Risk Score Statistics
```sql
SELECT 
    AVG(predicted_risk) as avg_risk,
    MIN(predicted_risk) as min_risk,
    MAX(predicted_risk) as max_risk,
    STDDEV(predicted_risk) as risk_stddev
FROM loan_predictions;
```

## Next Steps

1. **Customize the dashboard** based on your specific needs
2. **Add more visualizations** as required
3. **Set up alerts** for unusual patterns
4. **Create scheduled reports** for stakeholders
5. **Implement row-level security** if needed

## Support

For issues with:
- **Power BI**: Check Microsoft Power BI documentation
- **PostgreSQL**: Check PostgreSQL documentation
- **Batch Scoring**: Check the batch scoring logs

---

**Note**: This setup provides a live, real-time dashboard that automatically refreshes with new data from the batch scoring pipeline.
