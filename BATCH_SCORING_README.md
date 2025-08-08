# Batch Credit Risk Scoring Pipeline

A complete end-to-end pipeline for batch credit risk scoring with PostgreSQL storage and Power BI live dashboard integration.

## 🚀 Features

- **Batch Processing**: Process thousands of loan applications at once
- **PostgreSQL Integration**: Store predictions in a production-ready database
- **Power BI Dashboard**: Real-time live dashboard with auto-refresh
- **Robust Error Handling**: Comprehensive logging and error recovery
- **CLI Interface**: Easy-to-use command line interface
- **Dry Run Mode**: Test processing without database writes

## 📋 Prerequisites

1. **PostgreSQL Database** (local or cloud)
2. **Python 3.8+** with required packages
3. **Power BI Desktop** (for dashboard creation)
4. **Trained ML Model** (from the main pipeline)

## 🛠️ Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment

Copy the example environment file and configure your database:

```bash
cp env.example .env
```

Edit `.env` with your PostgreSQL credentials:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=credit_risk_db
DB_USER=postgres
DB_PASSWORD=your_password_here
```

### 3. Set Up Database

```bash
python setup_database.py
```

This will:
- Create the database if it doesn't exist
- Create the `loan_predictions` table
- Set up performance indexes
- Test the connection

## 📊 Database Schema

The `loan_predictions` table has the following structure:

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Auto-increment primary key |
| `loan_amnt` | FLOAT | Loan amount requested |
| `annual_inc` | FLOAT | Annual income |
| `emp_length` | VARCHAR(50) | Employment length |
| `purpose` | VARCHAR(100) | Loan purpose |
| `home_ownership` | VARCHAR(50) | Home ownership status |
| `fico_range_high` | INTEGER | FICO credit score |
| `predicted_risk` | FLOAT | ML model risk score (0-1) |
| `decision` | VARCHAR(20) | Decision (Approved/Rejected) |
| `timestamp` | TIMESTAMP | When prediction was made |

## 🎯 Usage

### Basic Batch Processing

```bash
# Process a CSV file with default model
python batch_score_to_postgres.py sample_batch_scoring.csv

# Use a specific model
python batch_score_to_postgres.py -m models/credit_risk_model.pkl data/applications.csv

# Dry run (process without saving to database)
python batch_score_to_postgres.py --dry-run sample_batch_scoring.csv
```

### Advanced Options

```bash
# Full command with all options
python batch_score_to_postgres.py \
    --csv-path data/new_applications.csv \
    --model-path models/xgboost_model.pkl \
    --db-url postgresql://user:pass@host:port/db \
    --dry-run
```

### Input CSV Format

Your CSV file must contain these required columns:

```csv
loan_amnt,annual_inc,emp_length,purpose,home_ownership,fico_range_high
5000,45000,2 years,debt_consolidation,RENT,720
15000,75000,5 years,credit_card,MORTGAGE,780
8000,60000,1 year,home_improvement,OWN,650
```

**Required Columns:**
- `loan_amnt`: Loan amount (numeric)
- `annual_inc`: Annual income (numeric)
- `emp_length`: Employment length (string, e.g., "2 years", "< 1 year")
- `purpose`: Loan purpose (string, e.g., "debt_consolidation", "credit_card")
- `home_ownership`: Home ownership (string, e.g., "RENT", "MORTGAGE", "OWN")

**Optional Columns:**
- `fico_range_high`: FICO credit score (numeric, 300-850)

## 📈 Power BI Dashboard Setup

### 1. Connect to Database

1. Open Power BI Desktop
2. Click **Get data** → **PostgreSQL database**
3. Enter connection details from your `.env` file
4. Select the `loan_predictions` table

### 2. Create Visualizations

Follow the detailed guide in `POWERBI_SETUP.md` to create:

- **Decision Counts Bar Chart**: Approved vs Rejected loans
- **Purpose-wise Pie Chart**: Loan decisions by purpose
- **Risk Distribution Histogram**: Distribution of risk scores
- **Recent Predictions Table**: Latest processed applications
- **Approval Rate Gauge**: Overall approval percentage
- **Risk by Purpose Chart**: Average risk scores by loan purpose

### 3. Set Up Auto-Refresh

Configure Power BI to refresh every 15 minutes for real-time updates.

## 🔧 Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_HOST` | localhost | PostgreSQL host |
| `DB_PORT` | 5432 | PostgreSQL port |
| `DB_NAME` | credit_risk_db | Database name |
| `DB_USER` | postgres | Database username |
| `DB_PASSWORD` | (empty) | Database password |

### Model Configuration

The pipeline supports different model types:
- **XGBoost**: Best for SHAP explanations
- **Logistic Regression**: Fast and interpretable
- **Random Forest**: Good balance of performance and interpretability

## 📝 Logging

The pipeline creates detailed logs in `batch_scoring.log`:

```
2024-01-15 10:30:15 - INFO - Loading model from app/model_simple.pkl
2024-01-15 10:30:16 - INFO - ✅ Model loaded successfully
2024-01-15 10:30:17 - INFO - Setting up database connection...
2024-01-15 10:30:18 - INFO - ✅ Database connection established
2024-01-15 10:30:19 - INFO - Loading CSV data...
2024-01-15 10:30:20 - INFO - ✅ Loaded 1000 records from CSV
2024-01-15 10:30:21 - INFO - Preprocessing input data...
2024-01-15 10:30:22 - INFO - ✅ Preprocessed 1000 records
2024-01-15 10:30:23 - INFO - Making predictions...
2024-01-15 10:30:24 - INFO - ✅ Made predictions for 1000 records
2024-01-15 10:30:25 - INFO - Saving predictions to database...
2024-01-15 10:30:26 - INFO - ✅ Successfully saved 1000 predictions to database
```

## 🚨 Error Handling

The pipeline includes comprehensive error handling:

- **File Not Found**: Validates input CSV and model files
- **Database Connection**: Tests connection before processing
- **Data Validation**: Checks required columns and data types
- **Transaction Rollback**: Reverts database changes on errors
- **Graceful Degradation**: Continues processing with warnings

## 📊 Performance

### Optimization Features

- **Bulk Inserts**: Uses SQLAlchemy bulk operations
- **Database Indexes**: Automatic index creation for fast queries
- **Connection Pooling**: Efficient database connection management
- **Memory Management**: Processes data in chunks for large files

### Expected Performance

| Records | Processing Time | Database Write |
|---------|----------------|----------------|
| 1,000 | ~30 seconds | ~5 seconds |
| 10,000 | ~3 minutes | ~30 seconds |
| 100,000 | ~25 minutes | ~5 minutes |

## 🔍 Monitoring

### Database Queries for Monitoring

```sql
-- Check recent activity
SELECT 
    DATE(timestamp) as date,
    COUNT(*) as predictions,
    AVG(predicted_risk) as avg_risk,
    SUM(CASE WHEN decision = 'Approved' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as approval_rate
FROM loan_predictions 
WHERE timestamp >= NOW() - INTERVAL '24 hours'
GROUP BY DATE(timestamp)
ORDER BY date DESC;

-- Check for errors or anomalies
SELECT 
    purpose,
    AVG(predicted_risk) as avg_risk,
    COUNT(*) as count
FROM loan_predictions 
GROUP BY purpose 
HAVING AVG(predicted_risk) > 0.8 OR COUNT(*) < 10;
```

## 🛡️ Security

### Best Practices

1. **Environment Variables**: Never hardcode database credentials
2. **Network Security**: Use VPN or firewall for database access
3. **Database Permissions**: Limit database user permissions
4. **SSL Connection**: Enable SSL for database connections
5. **Regular Updates**: Keep dependencies updated

### Security Configuration

```env
# Enable SSL for database connection
ENCRYPT_CONNECTION=true
SSL_MODE=require

# Use connection pooling
POOL_SIZE=10
MAX_OVERFLOW=20
```

## 🔄 Automation

### Cron Job Setup

For automated batch processing:

```bash
# Add to crontab (process every hour)
0 * * * * cd /path/to/credit-risk-scoring-engine && python batch_score_to_postgres.py /path/to/new_applications.csv

# Process daily at 2 AM
0 2 * * * cd /path/to/credit-risk-scoring-engine && python batch_score_to_postgres.py /path/to/daily_applications.csv
```

### CI/CD Integration

Example GitHub Actions workflow:

```yaml
name: Batch Scoring Pipeline
on:
  push:
    paths: ['data/new_applications.csv']

jobs:
  batch-score:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run batch scoring
        run: python batch_score_to_postgres.py data/new_applications.csv
        env:
          DB_HOST: ${{ secrets.DB_HOST }}
          DB_PASSWORD: ${{ secrets.DB_PASSWORD }}
```

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   ```bash
   # Check PostgreSQL is running
   sudo systemctl status postgresql
   
   # Test connection
   psql -h localhost -U postgres -d credit_risk_db
   ```

2. **Model Loading Error**
   ```bash
   # Check model file exists
   ls -la app/model_simple.pkl
   
   # Verify model compatibility
   python -c "import joblib; model = joblib.load('app/model_simple.pkl'); print(type(model))"
   ```

3. **CSV Format Issues**
   ```bash
   # Validate CSV structure
   head -5 sample_batch_scoring.csv
   
   # Check for missing columns
   python -c "import pandas as pd; df = pd.read_csv('sample_batch_scoring.csv'); print(df.columns.tolist())"
   ```

### Debug Mode

Enable debug logging:

```bash
# Set environment variable
export LOG_LEVEL=DEBUG

# Run with verbose output
python batch_score_to_postgres.py --dry-run sample_batch_scoring.csv
```

## 📞 Support

For issues and questions:

1. **Check logs**: Review `batch_scoring.log` for detailed error messages
2. **Database issues**: Verify PostgreSQL connection and permissions
3. **Model issues**: Ensure model file is compatible and not corrupted
4. **Power BI issues**: Follow the setup guide in `POWERBI_SETUP.md`

## 🎯 Next Steps

1. **Customize the pipeline** for your specific needs
2. **Add more visualizations** to the Power BI dashboard
3. **Implement alerts** for unusual patterns
4. **Set up automated monitoring** and reporting
5. **Scale the solution** for production workloads

---

**Note**: This pipeline is designed for production use and includes enterprise-grade features like comprehensive logging, error handling, and security best practices.
