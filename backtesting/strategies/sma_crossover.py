"""
Simple Moving Average Crossover Strategy
"""
import pandas as pd
import numpy as np
from typing import Dict, Any
from .base_strategy import BaseStrategy

class SMACrossoverStrategy(BaseStrategy):
    """Simple Moving Average Crossover Strategy"""
    
    def __init__(self, short_window: int = 20, long_window: int = 50, **kwargs):
        """
        Initialize strategy
        
        Args:
            short_window: Short-term moving average window
            long_window: Long-term moving average window
        """
        super().__init__(short_window=short_window, long_window=long_window, **kwargs)
        self.short_window = short_window
        self.long_window = long_window
    
    def generate_signals(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate buy/sell signals based on SMA crossover
        
        Args:
            data: DataFrame with market data containing 'Close' column
            
        Returns:
            Dictionary with signals and additional info
        """
        # Calculate moving averages
        short_ma = data['Close'].rolling(window=self.short_window).mean()
        long_ma = data['Close'].rolling(window=self.long_window).mean()
        
        # Generate signals
        signals = pd.DataFrame(index=data.index)
        signals['short_ma'] = short_ma
        signals['long_ma'] = long_ma
        signals['signal'] = 0
        
        # Buy signal when short MA crosses above long MA
        # Use .loc for proper indexing
        if len(data) > self.short_window:
            signals.loc[data.index[self.short_window]:, 'signal'] = np.where(
                short_ma.iloc[self.short_window:] > long_ma.iloc[self.short_window:], 1, 0
            )
        
        # Sell signal when short MA crosses below long MA
        signals['positions'] = signals['signal'].diff()
        
        # Convert to dictionary for easier handling
        latest_signal = signals['positions'].iloc[-1] if len(signals) > 0 else 0
        signal_type = "BUY" if latest_signal > 0 else "SELL" if latest_signal < 0 else "HOLD"
        
        return {
            'signal': signal_type,
            'signal_strength': abs(latest_signal),
            'short_ma': short_ma.iloc[-1] if len(short_ma) > 0 else 0,
            'long_ma': long_ma.iloc[-1] if len(long_ma) > 0 else 0,
            'close_price': data['Close'].iloc[-1] if len(data) > 0 else 0
        }