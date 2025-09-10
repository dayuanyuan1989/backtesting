"""
Mean Reversion Strategy
"""
import pandas as pd
import numpy as np
from typing import Dict, Any
from .base_strategy import BaseStrategy

class MeanReversionStrategy(BaseStrategy):
    """Mean Reversion Strategy based on Z-score"""
    
    def __init__(self, window: int = 20, z_threshold: float = 1.5, **kwargs):
        """
        Initialize strategy
        
        Args:
            window: Lookback window for calculating mean and std
            z_threshold: Z-score threshold for generating signals
        """
        super().__init__(window=window, z_threshold=z_threshold, **kwargs)
        self.window = window
        self.z_threshold = z_threshold
    
    def generate_signals(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate buy/sell signals based on mean reversion
        
        Args:
            data: DataFrame with market data containing 'Close' column
            
        Returns:
            Dictionary with signals and additional info
        """
        if len(data) < self.window:
            return {'signal': 'HOLD', 'z_score': 0}
        
        # Calculate rolling mean and std
        rolling_mean = data['Close'].rolling(window=self.window).mean()
        rolling_std = data['Close'].rolling(window=self.window).std()
        
        # Calculate z-score
        current_price = data['Close'].iloc[-1]
        mean = rolling_mean.iloc[-1]
        std = rolling_std.iloc[-1]
        
        if std == 0:
            return {'signal': 'HOLD', 'z_score': 0}
        
        z_score = (current_price - mean) / std
        
        # Generate signals
        if z_score < -self.z_threshold:
            signal = "BUY"  # Price is below mean, expect reversion
        elif z_score > self.z_threshold:
            signal = "SELL"  # Price is above mean, expect reversion
        else:
            signal = "HOLD"
        
        return {
            'signal': signal,
            'z_score': z_score,
            'current_price': current_price,
            'mean': mean,
            'std': std
        }