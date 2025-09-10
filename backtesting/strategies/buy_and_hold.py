"""
Buy and Hold Strategy
"""
import pandas as pd
from typing import Dict, Any
from .base_strategy import BaseStrategy

class BuyAndHoldStrategy(BaseStrategy):
    """Simple Buy and Hold Strategy"""
    
    def __init__(self, **kwargs):
        """
        Initialize strategy
        """
        super().__init__(**kwargs)
        self.has_bought = False
    
    def generate_signals(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate buy/sell signals (buy once and hold)
        
        Args:
            data: DataFrame with market data containing 'Close' column
            
        Returns:
            Dictionary with signals
        """
        # Buy on the first day and hold
        if not self.has_bought and len(data) > 0:
            self.has_bought = True
            return {'signal': 'BUY'}
        else:
            return {'signal': 'HOLD'}