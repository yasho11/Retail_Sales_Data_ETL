# config.py
from dataclasses import dataclass

@dataclass
class ETLConfig:
    """Configuration for ETL pipeline"""
    database_name: str = 'retail_etl.db'
    log_file: str = 'etl_pipeline.log'
    chunk_size: int = 10000  # For large file processing
    
    # Column configurations
    required_columns = [
        'transaction_id', 'date', 'customer_id', 'gender', 'age',
        'product_category', 'item_purchased', 'quantity', 
        'price_per_unit', 'total_amount', 'payment_method', 'review_rating'
    ]
    
    # Data quality rules
    min_review_rating: float = 1.0
    max_review_rating: float = 5.0
    min_age: int = 0
    max_age: int = 120