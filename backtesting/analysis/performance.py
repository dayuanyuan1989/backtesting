"""
Performance analysis and reporting module
"""
import pandas as pd
import numpy as np
from typing import Dict, Optional
import logging
import warnings

logger = logging.getLogger(__name__)

# Try to import plotting libraries, but handle ImportError gracefully
try:
    import matplotlib.pyplot as plt
    import matplotlib.font_manager as fm
    MATPLOTLIB_AVAILABLE = True
    
    # Suppress font warnings
    warnings.filterwarnings("ignore", category=UserWarning, module="matplotlib")
    
    # Configure matplotlib for better Chinese character support
    plt.rcParams['axes.unicode_minus'] = False  # Show '+' and '-' correctly
    
    # Try to find a font that supports Chinese characters
    chinese_fonts = ['SimHei', 'Microsoft YaHei', 'STHeiti', 'Songti SC', 'Noto Sans CJK', 'WenQuanYi Micro Hei']
    available_fonts = [f.name for f in fm.fontManager.ttflist]
    
    # Find a suitable font
    font_to_use = None
    for font in chinese_fonts:
        if font in available_fonts:
            font_to_use = font
            break
    
    # If we found a suitable font, configure matplotlib to use it
    if font_to_use:
        plt.rcParams['font.sans-serif'] = [font_to_use]
        
except (ImportError, AttributeError):
    MATPLOTLIB_AVAILABLE = False
    logger.warning("Matplotlib not available. Plotting functionality will be disabled.")

class PerformanceAnalyzer:
    """Analyze and report on backtest performance"""
    
    def __init__(self):
        """Initialize performance analyzer"""
        pass
    
    def calculate_metrics(self, portfolio_values: list, initial_capital: float) -> Dict:
        """
        Calculate performance metrics
        
        Args:
            portfolio_values: List of portfolio values over time
            initial_capital: Initial capital amount
            
        Returns:
            Dictionary with performance metrics
        """
        # Handle empty portfolio values
        if not portfolio_values:
            return {
                'total_return_percent': 0,
                'annualized_volatility_percent': 0,
                'sharpe_ratio': 0,
                'max_drawdown_percent': 0,
                'win_rate_percent': 0,
                'final_portfolio_value': initial_capital,
                'initial_capital': initial_capital
            }
        
        # Convert to pandas Series
        portfolio_series = pd.Series(portfolio_values)
        
        # Calculate returns
        returns = portfolio_series.pct_change().dropna()
        
        # Basic metrics
        total_return = (portfolio_values[-1] / initial_capital - 1) * 100
        volatility = returns.std() * np.sqrt(252) * 100  # Annualized
        sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252) if returns.std() > 0 else 0
        
        # Max drawdown
        cumulative = portfolio_series / initial_capital
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min() * 100 if len(drawdown) > 0 else 0
        
        # Win rate (simplified)
        positive_periods = (returns > 0).sum()
        total_periods = len(returns)
        win_rate = (positive_periods / total_periods * 100) if total_periods > 0 else 0
        
        return {
            'total_return_percent': total_return,
            'annualized_volatility_percent': volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown_percent': max_drawdown,
            'win_rate_percent': win_rate,
            'final_portfolio_value': portfolio_values[-1],
            'initial_capital': initial_capital
        }
    
    def plot_performance(self, results: Dict, save_path: Optional[str] = None):
        """
        Plot performance chart
        
        Args:
            results: Backtest results dictionary
            save_path: Path to save the plot (optional)
        """
        if not MATPLOTLIB_AVAILABLE:
            logger.warning("Plotting functionality is not available because matplotlib is not installed or has compatibility issues.")
            return
            
        # Check if we have data to plot
        portfolio_values = results.get('portfolio_values', [])
        data = results.get('data')
        
        if not portfolio_values or len(portfolio_values) == 0:
            logger.warning("No portfolio values available to plot.")
            return
            
        if data is None or len(data) == 0:
            logger.warning("No data available to plot.")
            return
            
        try:
            # Temporarily suppress warnings for the plotting
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                
                # Create the plot
                fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
                
                # Portfolio value chart
                dates = data.index[:len(portfolio_values)]
                
                ax1.plot(dates, portfolio_values, label='投资组合价值', color='blue')
                ax1.set_title(f"{results['symbol']} 投资组合表现")
                ax1.set_ylabel('投资组合价值 (￥)')
                ax1.legend()
                ax1.grid(True)
                
                # Drawdown chart
                portfolio_series = pd.Series(portfolio_values)
                cumulative = portfolio_series / results['initial_capital']
                running_max = cumulative.expanding().max()
                drawdown = (cumulative - running_max) / running_max * 100
                
                ax2.fill_between(dates, drawdown, 0, alpha=0.3, color='red')
                ax2.set_title('随时间变化的回撤')
                ax2.set_ylabel('回撤 (%)')
                ax2.set_xlabel('日期')
                ax2.grid(True)
                
                plt.tight_layout()
                
                if save_path:
                    plt.savefig(save_path, dpi=300, bbox_inches='tight')
                    logger.info(f"性能图表已保存到 {save_path}")
                
                plt.show()
            
        except Exception as e:
            logger.error(f"绘制性能图表时出错: {str(e)}")
    
    def generate_report(self, results: Dict) -> str:
        """
        Generate a text report of the backtest results
        
        Args:
            results: Backtest results dictionary
            
        Returns:
            Formatted report string
        """
        metrics = self.calculate_metrics(
            results.get('portfolio_values', []),
            results.get('initial_capital', 0)
        )
        
        report = f"""
回测报告
========

股票代码: {results.get('symbol', 'N/A')}
回测期间: {results.get('start_date', 'N/A')} 至 {results.get('end_date', 'N/A')}
初始资金: ¥{metrics['initial_capital']:,.2f}
最终投资组合价值: ¥{metrics['final_portfolio_value']:,.2f}

性能指标
--------
总收益率: {metrics['total_return_percent']:.2f}%
年化波动率: {metrics['annualized_volatility_percent']:.2f}%
夏普比率: {metrics['sharpe_ratio']:.2f}
最大回撤: {metrics['max_drawdown_percent']:.2f}%
胜率: {metrics['win_rate_percent']:.2f}%

风险指标
--------
夏普比率衡量经风险调整后的收益（越高越好）。
最大回撤显示最大的峰值到谷值的下降幅度（越低越好）。
        """
        
        return report