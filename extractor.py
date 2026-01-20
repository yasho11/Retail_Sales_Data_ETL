# extractor.py
import pandas as pd
from typing import List, Union
import os

class Extractor:
    def __init__(self, file_paths: List[str]):
        self.file_paths = file_paths
        self.raw_data = []
        self.supported_formats = ['.csv', '.xlsx', '.xls', '.json']

    def _validate_file(self, file_path: str) -> bool:
        """Check if file exists and format is supported"""
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            return False
        
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext not in self.supported_formats:
            print(f"Unsupported file format: {file_ext} for {file_path}")
            return False
        
        return True

    def _read_file(self, file_path: str) -> pd.DataFrame:
        """Read file based on its extension"""
        file_ext = os.path.splitext(file_path)[1].lower()
        
        try:
            if file_ext == '.csv':
                df = pd.read_csv(file_path)
            elif file_ext in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            elif file_ext == '.json':
                df = pd.read_json(file_path)
            else:
                raise ValueError(f"Unsupported format: {file_ext}")
            
            print(f"✓ Loaded {file_path} with {df.shape[0]} rows and {df.shape[1]} columns.")
            return df
            
        except Exception as e:
            print(f"✗ Error reading {file_path}: {e}")
            raise

    def read_files(self) -> List[pd.DataFrame]:
        """Read multiple files into Pandas DataFrames"""
        self.raw_data = []
        
        for file_path in self.file_paths:
            if self._validate_file(file_path):
                try:
                    df = self._read_file(file_path)
                    self.raw_data.append(df)
                except Exception as e:
                    print(f"Failed to process {file_path}: {e}")
        
        if not self.raw_data:
            raise ValueError("No data was loaded. Check file paths and formats.")
            
        return self.raw_data