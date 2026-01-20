# main.py
import sys
from extractor import Extractor
from transformer import Transformer
from loader import Loader
from config import ETLConfig
from logger import setup_logger

def run_etl_pipeline(file_paths, config: ETLConfig = None):
    """Run complete ETL pipeline"""
    
    if config is None:
        config = ETLConfig()
    
    logger = setup_logger(config.log_file)
    logger.info("=== Starting ETL Pipeline ===")
    
    try:
        # ----------------------------
        # Step 1: Extract
        # ----------------------------
        logger.info("[1] Extracting data...")
        extractor = Extractor(file_paths)
        raw_data = extractor.read_files()
        logger.info(f"Extracted {len(raw_data)} datasets.")
        
        if not raw_data:
            logger.error("No data extracted. Exiting pipeline.")
            return None

        # ----------------------------
        # Step 2: Transform
        # ----------------------------
        logger.info("[2] Transforming data...")
        transformer = Transformer(raw_data)
        cleaned_data = transformer.clean_and_merge()
        
        if cleaned_data is None or cleaned_data.empty:
            logger.error("Transformed data is empty. Exiting pipeline.")
            return None
            
        logger.info(f"Cleaned data shape: {cleaned_data.shape}")
        
        # Data quality check
        missing_values = cleaned_data.isnull().sum().sum()
        if missing_values > 0:
            logger.warning(f"Data still contains {missing_values} missing values")
        
        # ----------------------------
        # Step 3: Load
        # ----------------------------
        logger.info("[3] Loading data into database...")
        loader = Loader(db_name=config.database_name)
        loader.connect_db()
        loader.create_tables()
        loader.load_data(cleaned_data)
        logger.info("Data loaded successfully into database.")
        
        # ----------------------------
        # Step 4: Analytics / BI Tables
        # ----------------------------
        logger.info("[4] Generating BI tables and metrics...")
        
        bi_table = loader.generate_bi_table()
        monthly_trends = loader.monthly_revenue_trends()
        top_products = loader.top_products_per_month(n=3)
        
        # Print summaries
        print("\n" + "="*50)
        print("BI SUMMARY REPORT")
        print("="*50)
        print(f"\nTotal Transactions: {len(cleaned_data):,}")
        print(f"Total Revenue: ${cleaned_data['total_amount'].sum():,.2f}")
        print(f"Average Transaction: ${cleaned_data['total_amount'].mean():,.2f}")
        
        print("\n=== Top 5 Product Categories ===")
        print(bi_table.head())
        
        print("\n=== Monthly Revenue Trends ===")
        print(monthly_trends.head())
        
        print("\n=== Recent Top Products ===")
        
        if not top_products.empty:
            
            top_products['month'] = top_products['month'].astype(str)
            
            
            valid_months = top_products['month'].str.match(r'^\d{4}-\d{2}$', na = False)
            top_products = top_products[valid_months]
            
            if not top_products.empty:
                recent_month = top_products['month'].max()
                recent_top = top_products[top_products['month'] == recent_month]
                print(recent_top)
            else:
                print('No valid monthly data found')
        else:
            print('No top products data available.')
        
        # Save reports to CSV
        bi_table.to_csv('bi_summary.csv', index=False)
        monthly_trends.to_csv('monthly_revenue.csv', index=False)
        top_products.to_csv('top_products.csv', index=False)
        
        logger.info("=== ETL Pipeline Completed Successfully ===")
        
        return {
            'loader': loader,
            'bi_table': bi_table,
            'monthly_trends': monthly_trends,
            'top_products': top_products
        }
        
    except Exception as e:
        logger.error(f"ETL Pipeline failed: {e}", exc_info=True)
        raise

if __name__ == "__main__":
    # Example usage with different file formats
    files = [
        'retail_sales.csv',
        'fashion_sales.csv',
        # 'additional_sales.json'  # Add more if needed
    ]
    
    config = ETLConfig(
        database_name='retail_sales_etl.db',
        log_file='etl_logs.log'
    )
    
    try:
        results = run_etl_pipeline(files, config)
        print("\n✓ ETL Pipeline completed successfully!")
        
    except FileNotFoundError as e:
        print(f"\n✗ File error: {e}")
        print("Please ensure the data files exist in the current directory.")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Pipeline failed: {e}")
        sys.exit(1)