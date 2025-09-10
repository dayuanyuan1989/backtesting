"""
Base strategy class for trading strategies
"""
from abc import ABC, abstractmethod
import pandas as pd
from typing import Dict, Any

class BaseStrategy(ABC):
    """Abstract base class for all trading strategies"""
    
    def __init__(self, **kwargs):
        """Initialize strategy with parameters"""
        self.parameters = kwargs
        self.position = 0  # Current position (number of shares)
        self.cash = 0      # Available cash
        self.portfolio_value = 0  # Total portfolio value
    
    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate trading signals based on the data
        
        Args:
            data: DataFrame with market data
            
        Returns:
            Dictionary with trading signals
        """
        pass
    
    def set_initial_capital(self, capital: float):
        """Set initial capital for the strategy"""
        self.cash = capital
        self.portfolio_value = capital
    
    def update_position(self, position: int):
        """Update current position"""
        self.position = position
    
    def update_cash(self, cash: float):
        """Update available cash"""
        self.cash = cash