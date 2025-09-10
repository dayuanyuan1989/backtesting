"""
Backtesting engine for simulating trading strategies
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from ..strategies.base_strategy import BaseStrategy
from ..data.data_provider import DataProvider
import logging

logger = logging.getLogger(__name__)

class BacktestEngine:
    """Main backtesting engine"""
    
    def __init__(self, initial_capital: float = 100000.0, commission: float = 0.001):
        """
        Initialize backtesting engine
        
        Args:
            initial_capital: Starting capital for the strategy
            commission: Transaction commission rate
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.data_provider = DataProvider()
        self.results = None
    
    def run_backtest(self, strategy: BaseStrategy, symbol: str, 
                     start_date: str, end_date: str) -> Dict:
        """
        Run backtest for a given strategy and symbol
        
        Args:
            strategy: Trading strategy instance
            symbol: Stock symbol to test
            start_date: Start date for backtest
            end_date: End date for backtest
            
        Returns:
            Dictionary with backtest results
        """
        # Fetch data
        logger.info(f"Fetching data for {symbol} from {start_date} to {end_date}")
        data = self.data_provider.get_stock_data(symbol, start_date, end_date)
        
        if data is None or data.empty:
            logger.error(f"No data available for {symbol}")
            return {}
        
        # Initialize strategy
        strategy.set_initial_capital(self.initial_capital)
        
        # Run backtest
        portfolio_values = []
        positions = []
        cash_values = []
        
        # Process each day
        for i in range(len(data)):
            current_data = data.iloc[:i+1] if i > 0 else data.iloc[[0]]
            
            # Generate signals
            signals = strategy.generate_signals(current_data)
            
            # For simplicity, we'll implement a basic buy/sell logic
            # In a real implementation, this would be more sophisticated
            if signals['signal'] == 'BUY' and strategy.cash > 0:
                # Buy as much as possible
                price = current_data['Close'].iloc[-1]
                shares_to_buy = int(strategy.cash / price)
                cost = shares_to_buy * price * (1 + self.commission)
                
                if cost <= strategy.cash:
                    strategy.update_position(strategy.position + shares_to_buy)
                    strategy.update_cash(strategy.cash - cost)
            
            elif signals['signal'] == 'SELL' and strategy.position > 0:
                # Sell all shares
                price = current_data['Close'].iloc[-1]
                revenue = strategy.position * price * (1 - self.commission)
                strategy.update_cash(strategy.cash + revenue)
                strategy.update_position(0)
            
            # Calculate portfolio value
            current_price = current_data['Close'].iloc[-1]
            portfolio_value = strategy.cash + strategy.position * current_price
            
            # Store values
            portfolio_values.append(portfolio_value)
            positions.append(strategy.position)
            cash_values.append(strategy.cash)
        
        # Calculate performance metrics
        returns = pd.Series(portfolio_values).pct_change().dropna()
        total_return = (portfolio_values[-1] / self.initial_capital - 1) * 100
        volatility = returns.std() * np.sqrt(252) * 100  # Annualized volatility
        sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252) if returns.std() > 0 else 0
        
        # Store results
        self.results = {
            'symbol': symbol,
            'start_date': start_date,
            'end_date': end_date,
            'initial_capital': self.initial_capital,
            'final_portfolio_value': portfolio_values[-1],
            'total_return_percent': total_return,
            'annualized_volatility_percent': volatility,
            'sharpe_ratio': sharpe_ratio,
            'portfolio_values': portfolio_values,
            'positions': positions,
            'cash_values': cash_values,
            'data': data
        }
        
        logger.info(f"Backtest completed for {symbol}")
        logger.info(f"Total return: {total_return:.2f}%")
        logger.info(f"Sharpe ratio: {sharpe_ratio:.2f}")
        
        return self.results
    
    def get_results(self) -> Optional[Dict]:
        """Get backtest results"""
        return self.results