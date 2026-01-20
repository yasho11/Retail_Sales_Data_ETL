# transformer.py
import pandas as pd
import numpy as np
from typing import Dict, List

class Transformer:
    def __init__(self, dataframes: List[pd.DataFrame]):
        self.dataframes = dataframes
        self.cleaned_data = None
        
        # Column mapping for different dataset formats
        self.column_mapping = {
            'date_purchase': 'date',
            'purchase_amount_(usd)': 'total_amount',
            'purchase_amount': 'total_amount',
            'customer_reference_id': 'customer_id',
            'item_purchased': 'item_purchased',
            'review_rating': 'review_rating',
            'payment_method': 'payment_method'
        }
        
        # Expected columns in final output
        self.expected_columns = [
            'transaction_id', 'date', 'customer_id', 'gender', 'age',
            'product_category', 'item_purchased', 'quantity', 
            'price_per_unit', 'total_amount', 'payment_method', 'review_rating'
        ]

    def _standardize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize column names across datasets"""
        df = df.copy()
        
        # Convert to lowercase and replace spaces with underscores
        df.columns = [col.strip().lower().replace(' ', '_') for col in df.columns]
        
        # Apply column mapping
        df.rename(columns=self.column_mapping, inplace=True)
        
        return df

    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values appropriately"""
        # Fill numeric columns with appropriate defaults
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            if col in ['age', 'quantity']:
                df[col] = df[col].fillna(0).astype(int)
            elif col in ['review_rating']:
                df[col] = df[col].fillna(df[col].median())
            else:
                df[col] = df[col].fillna(0)
        
        # Fill categorical/text columns
        text_cols = df.select_dtypes(include=['object']).columns
        for col in text_cols:
            if col in ['gender', 'payment_method']:
                df[col] = df[col].fillna('Unknown')
            else:
                df[col] = df[col].fillna('')
        
        return df

    def _generate_transaction_id(self, df: pd.DataFrame, idx: int) -> pd.DataFrame:
        """Generate transaction IDs if missing"""
        if 'transaction_id' not in df.columns:
            # Create unique transaction IDs
            df['transaction_id'] = [f"TXN-{idx}-{i:06d}" for i in range(len(df))]
        
        return df

    def _ensure_required_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ensure all required columns exist"""
        for col in self.expected_columns:
            if col not in df.columns:
                df[col] = None  # Add missing columns with null values
        
        # Reorder columns to match expected order
        df = df[self.expected_columns]
        
        return df

    def clean_and_merge(self) -> pd.DataFrame:
        """Clean and merge multiple datasets into a single dataframe"""
        cleaned_dfs = []
        
        for idx, df in enumerate(self.dataframes):
            df = df.copy()
            
            # Step 1: Standardize columns
            df = self._standardize_columns(df)
            
            # Step 2: Generate transaction ID if missing
            df = self._generate_transaction_id(df, idx)
            
            # Step 3: Handle missing values
            df = self._handle_missing_values(df)
            
            # Step 4: Convert and standardize dates
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'], errors='coerce')
                # Handle different date formats
                if df['date'].isnull().any():
                    df['date'] = pd.to_datetime(df['date'], format='%d-%m-%Y', errors='coerce')
                df['date'] = df['date'].dt.strftime('%Y-%m-%d')
            
            # Step 5: Compute total_amount if missing
            if 'total_amount' not in df.columns or df['total_amount'].isnull().all():
                if 'quantity' in df.columns and 'price_per_unit' in df.columns:
                    df['total_amount'] = df['quantity'] * df['price_per_unit']
            
            # Step 6: Add missing product category if needed
            if 'product_category' not in df.columns:
                df['product_category'] = 'Fashion'  # Default for fashion dataset
            
            # Step 7: Ensure all required columns exist
            df = self._ensure_required_columns(df)
            
            cleaned_dfs.append(df)
        
        # Merge all cleaned dataframes
        if cleaned_dfs:
            self.cleaned_data = pd.concat(cleaned_dfs, ignore_index=True, sort=False)
            
            # Final cleanup
            self.cleaned_data = self._handle_missing_values(self.cleaned_data)
            
            # Remove potential duplicates
            self.cleaned_data = self.cleaned_data.drop_duplicates(subset=['transaction_id'], keep='first')
            
            print(f"✓ Merged data shape: {self.cleaned_data.shape}")
            print(f"✓ Columns: {list(self.cleaned_data.columns)}")
        
        print(f'\n Data Stats:')
        print(f'  Total rows: {len(self.cleaned_data)}')
        print(f'  Non-null dates: {self.cleaned_data['date'].notnull().sum()}')
        print(f'  Invalid dates: {self.cleaned_data['date'].isnull().sum()}')
        
        invalid_dates = self.cleaned_data[self.cleaned_data['date'].isnull()|
                                         (self.cleaned_data['date']=='')]
        
        if not invalid_dates.empty:
            print(f'\n Foound {len(invalid_dates)} rows with invalid dates')
            print('Sample of problematic rows: ')
            print(invalid_dates[['transaction_id', 'date']].head())
        
        return self.cleaned_data