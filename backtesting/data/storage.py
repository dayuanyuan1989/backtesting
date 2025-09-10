"""
Data storage and management module
"""
import pandas as pd
import os
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class DataStorage:
    """Handles storage and management of stock data"""
    
    def __init__(self, data_dir: str = "data/historical"):
        """
        Initialize data storage
        
        Args:
            data_dir: Directory to store historical data
        """
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
    
    def save_data(self, symbol: str, data: pd.DataFrame, format: str = "csv") -> bool:
        """
        Save stock data to storage
        
        Args:
            symbol: Stock symbol
            data: DataFrame with stock data
            format: Storage format ('csv', 'parquet')
            
        Returns:
            True if successful, False otherwise
        """
        try:
            filename = f"{symbol.replace('.', '_')}.{format}"
            filepath = os.path.join(self.data_dir, filename)
            
            if format == "csv":
                data.to_csv(filepath)
            elif format == "parquet":
                data.to_parquet(filepath)
            else:
                logger.error(f"Unsupported format: {format}")
                return False
                
            logger.info(f"Saved data for {symbol} to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving data for {symbol}: {str(e)}")
            return False
    
    def load_data(self, symbol: str, format: str = "csv") -> Optional[pd.DataFrame]:
        """
        Load stock data from storage
        
        Args:
            symbol: Stock symbol
            format: Storage format ('csv', 'parquet')
            
        Returns:
            DataFrame with stock data or None if not found/error
        """
        try:
            filename = f"{symbol.replace('.', '_')}.{format}"
            filepath = os.path.join(self.data_dir, filename)
            
            if not os.path.exists(filepath):
                logger.warning(f"Data file not found: {filepath}")
                return None
                
            if format == "csv":
                data = pd.read_csv(filepath, index_col=0)
            elif format == "parquet":
                data = pd.read_parquet(filepath)
            else:
                logger.error(f"Unsupported format: {format}")
                return None
                
            logger.info(f"Loaded data for {symbol} from {filepath}")
            return data
            
        except Exception as e:
            logger.error(f"Error loading data for {symbol}: {str(e)}")
            return None