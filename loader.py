# loader_sqlite.py
import sqlite3
import pandas as pd
from typing import Optional, Dict, Any
import logging

class Loader:
    def __init__(self, db_name: str = 'retail_etl.db'):
        self.db_name = db_name
        self.conn = None
        self.logger = logging.getLogger(__name__)

    def connect_db(self) -> sqlite3.Connection:
        """Connect to SQLite database with error handling"""
        try:
            self.conn = sqlite3.connect(self.db_name)
            # Enable foreign keys
            self.conn.execute("PRAGMA foreign_keys = ON")
            # Better performance for bulk inserts
            self.conn.execute("PRAGMA journal_mode = WAL")
            self.logger.info(f"Connected to database: {self.db_name}")
            return self.conn
        except sqlite3.Error as e:
            self.logger.error(f"Database connection failed: {e}")
            raise

    def create_tables(self) -> None:
        """Create normalized tables for retail sales"""
        try:
            # Enable foreign key support
            self.conn.execute("PRAGMA foreign_keys = ON")
            
            # Create customers table (optional normalization)
            customers_query = """
            CREATE TABLE IF NOT EXISTS customers (
                customer_id TEXT PRIMARY KEY,
                gender TEXT,
                age INTEGER
            );
            """
            
            # Create products table (optional normalization)
            products_query = """
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_category TEXT,
                item_purchased TEXT,
                price_per_unit REAL
            );
            """
            
            # Main sales table with foreign keys (optional)
            sales_query = """
            CREATE TABLE IF NOT EXISTS sales (
                transaction_id TEXT PRIMARY KEY,
                date TEXT,
                customer_id TEXT,
                product_id INTEGER,
                quantity INTEGER,
                total_amount REAL,
                payment_method TEXT,
                review_rating REAL,
                loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            );
            """
            
            # Simple sales table (without normalization - use this for simplicity)
            simple_sales_query = """
            CREATE TABLE IF NOT EXISTS sales (
                transaction_id TEXT PRIMARY KEY,
                date TEXT,
                customer_id TEXT,
                gender TEXT,
                age INTEGER,
                product_category TEXT,
                item_purchased TEXT,
                quantity INTEGER,
                price_per_unit REAL,
                total_amount REAL,
                payment_method TEXT,
                review_rating REAL,
                loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
            
            # Create indexes for better query performance
            index_queries = [
                "CREATE INDEX IF NOT EXISTS idx_date ON sales(date);",
                "CREATE INDEX IF NOT EXISTS idx_product_category ON sales(product_category);",
                "CREATE INDEX IF NOT EXISTS idx_customer_id ON sales(customer_id);",
                "CREATE INDEX IF NOT EXISTS idx_payment_method ON sales(payment_method);"
            ]
            
            # Execute all queries
            self.conn.execute(simple_sales_query)  # Use simple version for demo
            for index_query in index_queries:
                self.conn.execute(index_query)
            
            self.conn.commit()
            self.logger.info("Tables created successfully")
            
        except sqlite3.Error as e:
            self.logger.error(f"Table creation failed: {e}")
            self.conn.rollback()
            raise

    def load_data(self, df: pd.DataFrame, table_name: str = 'sales', 
                  chunk_size: int = 1000, replace: bool = True) -> None:
        """Load data in chunks for better performance with large datasets"""
        try:
            # Add load timestamp
            df['loaded_at'] = pd.Timestamp.now()
            
            if replace:
                self.conn.execute(f'DELETE FROM {table_name}')
                self.logger.info(f'Cleared existing dar from {table_name}')
            
            # Load in chunks for better memory management
            total_rows = len(df)
            for i in range(0, total_rows, chunk_size):
                chunk = df.iloc[i:i + chunk_size]
                chunk.to_sql(
                    table_name, 
                    self.conn, 
                    if_exists='append', 
                    index=False,
                    method='multi'  # Multi-row insert for better performance
                )
                progress = min(i + chunk_size, total_rows)
                self.logger.debug(f"Loaded {progress}/{total_rows} rows")
            
            self.conn.commit()
            self.logger.info(f"Successfully loaded {total_rows} rows into {table_name}")
            
        except Exception as e:
            self.logger.error(f"Data loading failed: {e}")
            self.conn.rollback()
            raise

    def backup_database(self, backup_path: str = None) -> str:
        """Create a backup of the database"""
        if backup_path is None:
            import datetime
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"{self.db_name}.backup_{timestamp}"
        
        try:
            backup_conn = sqlite3.connect(backup_path)
            with backup_conn:
                self.conn.backup(backup_conn)
            backup_conn.close()
            self.logger.info(f"Database backed up to: {backup_path}")
            return backup_path
        except sqlite3.Error as e:
            self.logger.error(f"Backup failed: {e}")
            raise

    def close(self) -> None:
        """Close database connection properly"""
        if self.conn:
            self.conn.close()
            self.logger.info("Database connection closed")

    # Your existing analytics methods remain the same...
    def generate_bi_table(self):
        """Create BI summary by product category"""
        query = """
        SELECT 
            product_category,
            COUNT(transaction_id) as total_transactions,
            SUM(total_amount) as total_revenue,
            AVG(total_amount) as avg_transaction,
            AVG(review_rating) as avg_rating
        FROM sales
        GROUP BY product_category
        ORDER BY total_revenue DESC;
        """
        return pd.read_sql(query, self.conn)

    def monthly_revenue_trends(self):
        """Generate monthly revenue trends"""
        query = """
        SELECT 
            strftime('%Y-%m', date) as month,
            SUM(total_amount) as monthly_revenue,
            COUNT(transaction_id) as transaction_count,
            AVG(total_amount) as avg_transaction_value
        FROM sales
        GROUP BY month
        ORDER BY month;
        """
        return pd.read_sql(query, self.conn)
    
    # Add this method to your Loader class in loader.py
    # Place it after the monthly_revenue_trends() method

    def top_products_per_month(self, n=3):
        """Find top N products per month by revenue"""
        query = f"""
        WITH ranked_products AS (
            SELECT 
                strftime('%Y-%m', date) as month,
                item_purchased,
                SUM(total_amount) as revenue,
                ROW_NUMBER() OVER (PARTITION BY strftime('%Y-%m', date) 
                              ORDER BY SUM(total_amount) DESC) as rank
            FROM sales
            GROUP BY month, item_purchased
        )
        SELECT month, item_purchased, revenue
        FROM ranked_products
        WHERE rank <= {n}
        ORDER BY month, revenue DESC;
        """
        return pd.read_sql(query, self.conn)

    # Context manager support
    def __enter__(self):
        self.connect_db()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()