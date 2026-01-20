# Retail ETL Pipeline

A comprehensive ETL (Extract, Transform, Load) pipeline for processing retail sales data with built-in analytics and reporting capabilities.

## Features

- **Multi-format Support**: Extract data from CSV, Excel (XLSX/XLS), and JSON files
- **Data Standardization**: Automatically standardize column names and data formats across different datasets
- **Data Quality Checks**: Built-in validation for data integrity and completeness
- **Database Integration**: Load processed data into SQLite with automatic table creation
- **Analytics & Reporting**: Generate BI summaries, monthly trends, and top product reports
- **Error Handling**: Comprehensive logging and error recovery mechanisms
- **Performance Optimized**: Chunk-based processing for large datasets

## Project Structure

```
etl-pipeline/
├── config.py           # Configuration settings and data classes
├── extractor.py        # Data extraction from multiple file formats
├── transformer.py      # Data cleaning and transformation logic
├── loader.py           # Database loading and analytics
├── logger.py           # Logging configuration
├── main.py            # Main ETL pipeline orchestration
├── requirements.txt   # Python dependencies
└── README.md         # This file
```

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd etl-pipeline
   ```

2. **Create virtual environment (optional but recommended)**
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic ETL Pipeline Execution

Run the complete ETL pipeline with default settings:

```python
from main import run_etl_pipeline

# Specify your data files
files = [
    'retail_sales.csv',
    'fashion_sales.xlsx',
    'additional_data.json'
]

# Run the pipeline
results = run_etl_pipeline(files)
```

### Configuration

Customize the pipeline behavior using `ETLConfig`:

```python
from config import ETLConfig

config = ETLConfig(
    database_name='my_retail_data.db',
    log_file='custom_etl.log',
    chunk_size=5000,
    min_age=18,
    max_age=100
)
```

### Command Line Execution

```bash
python main.py
```

## Data Format Requirements

### Supported File Formats
- CSV (.csv)
- Excel (.xlsx, .xls)
- JSON (.json)

### Expected Data Columns
The pipeline expects the following columns (column names are automatically standardized):

| Column | Type | Description |
|--------|------|-------------|
| transaction_id | String | Unique transaction identifier |
| date | Date | Transaction date (YYYY-MM-DD) |
| customer_id | String | Customer identifier |
| gender | String | Customer gender |
| age | Integer | Customer age |
| product_category | String | Product category |
| item_purchased | String | Item name |
| quantity | Integer | Quantity purchased |
| price_per_unit | Float | Price per unit |
| total_amount | Float | Total transaction amount |
| payment_method | String | Payment method used |
| review_rating | Float | Customer review rating (1-5) |

### Column Name Standardization
The pipeline automatically maps common column name variations:
- `date_purchase` → `date`
- `purchase_amount_(usd)` → `total_amount`
- `customer_reference_id` → `customer_id`

## Output

### Database Tables
The pipeline creates and populates the following SQLite tables:

**Main Sales Table** (`sales`):
- Contains all processed transaction data
- Includes timestamp of data loading (`loaded_at`)

**Analytics Views** (generated on-demand):
- BI summary by product category
- Monthly revenue trends
- Top products per month

### Generated Reports
The pipeline automatically generates and saves:
1. `bi_summary.csv` - Business intelligence summary
2. `monthly_revenue.csv` - Monthly revenue trends
3. `top_products.csv` - Top products per month
4. `etl_pipeline.log` - Complete pipeline execution log

## Customization

### Adding New Data Sources

1. **Update `Extractor` class** in `extractor.py`:
   ```python
   # Add new file format support
   self.supported_formats = ['.csv', '.xlsx', '.xls', '.json', '.parquet']
   
   # Add corresponding read method
   if file_ext == '.parquet':
       df = pd.read_parquet(file_path)
   ```

2. **Update `Transformer` class** in `transformer.py`:
   ```python
   # Add new column mappings
   self.column_mapping.update({
       'new_column_name': 'standard_column_name',
   })
   ```

### Adding Data Quality Rules

Update `config.py` to add new validation rules:

```python
@dataclass
class ETLConfig:
    # ... existing config ...
    
    # Add new data quality rules
    min_quantity: int = 1
    max_quantity: int = 100
    valid_payment_methods: List[str] = field(default_factory=lambda: 
        ['Credit Card', 'Debit Card', 'Cash', 'PayPal'])
```

## Error Handling

The pipeline includes comprehensive error handling:

1. **File Validation**: Checks file existence and format support
2. **Data Validation**: Validates data types, ranges, and required columns
3. **Database Operations**: Transaction rollback on failure
4. **Logging**: Detailed logs saved to file and console
5. **Backup**: Automatic database backup before operations

## Performance Considerations

- **Chunk Processing**: Large files are processed in configurable chunks (default: 10,000 rows)
- **Database Indexing**: Automatic index creation for frequently queried columns
- **WAL Mode**: SQLite Write-Ahead Logging enabled for better concurrency
- **Memory Management**: Data processed in batches to minimize memory usage

## Dependencies

- **pandas**: Data manipulation and analysis
- **openpyxl**: Excel file support
- **sqlite3**: Database operations (built-in)
- **logging**: Logging framework (built-in)

Install all dependencies:
```bash
pip install pandas openpyxl
```

## Logging

Logs are written to both file and console with the following format:
```
2024-01-20 10:30:45 - __main__ - INFO - Starting ETL Pipeline
2024-01-20 10:30:46 - __main__ - INFO - Extracting data...
2024-01-20 10:30:47 - extractor - INFO - ✓ Loaded retail_sales.csv with 10000 rows and 12 columns.
```

## Troubleshooting

### Common Issues

1. **File not found error**
   - Ensure files are in the correct directory
   - Check file path spelling and case sensitivity

2. **Column name mismatches**
   - Check the `column_mapping` in `transformer.py`
   - Add custom mappings for your dataset

3. **Database locked errors**
   - Ensure only one instance is accessing the database
   - Check for proper connection closure

4. **Memory issues with large files**
   - Reduce `chunk_size` in `ETLConfig`
   - Process files individually

### Debug Mode

Enable debug logging by modifying `logger.py`:
```python
logging.basicConfig(
    level=logging.DEBUG,  # Change from INFO to DEBUG
    # ... rest of configuration
)
```

## License

This project is available for use under the MIT License.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## Support

For issues, questions, or feature requests:
1. Check the [Issues](https://github.com/yourusername/retail-etl/issues) page
2. Review the troubleshooting section above
3. Create a new issue with detailed description

---

**Note**: This pipeline is designed for retail sales data but can be adapted for other domains by modifying the configuration and transformation logic.