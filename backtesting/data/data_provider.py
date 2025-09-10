"""
Data provider module for fetching stock data from various sources
"""
import yfinance as yf
import pandas as pd
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)

class DataProvider:
    """Data provider for US and Hong Kong stock markets"""
    
    def __init__(self):
        """Initialize the data provider"""
        pass
    
    def get_stock_data(self, symbol: str, start_date: str, end_date: str, 
                      interval: str = "1d") -> Optional[pd.DataFrame]:
        """
        Fetch stock data for a given symbol
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL', '00001.HK')
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            interval: Data interval ('1d', '1wk', '1mo')
            
        Returns:
            DataFrame with stock data or None if error
        """
        try:
            # For Hong Kong stocks, yfinance expects the format with '.HK'
            ticker = yf.Ticker(symbol)
            data = ticker.history(start=start_date, end=end_date, interval=interval)
            
            if data.empty:
                logger.warning(f"No data found for symbol {symbol}")
                return None
                
            # Add symbol column
            data['symbol'] = symbol
            return data
            
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {str(e)}")
            return None
    
    def get_multiple_stocks(self, symbols: List[str], start_date: str, 
                           end_date: str, interval: str = "1d") -> pd.DataFrame:
        """
        Fetch data for multiple stocks
        
        Args:
            symbols: List of stock symbols
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            interval: Data interval ('1d', '1wk', '1mo')
            
        Returns:
            DataFrame with stock data for all symbols
        """
        all_data = []
        
        for symbol in symbols:
            data = self.get_stock_data(symbol, start_date, end_date, interval)
            if data is not None:
                all_data.append(data)
        
        if all_data:
            return pd.concat(all_data)
        else:
            return pd.DataFrame()