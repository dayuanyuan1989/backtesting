"""
Main entry point for the backtesting system
"""
import argparse
import logging
from datetime import datetime, timedelta
from backtesting.engine.backtest import BacktestEngine
from backtesting.strategies.sma_crossover import SMACrossoverStrategy
from backtesting.analysis.performance import PerformanceAnalyzer

def setup_logging():
    """Set up logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def main():
    """Main entry point"""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    # Set up argument parser
    parser = argparse.ArgumentParser(description='美股和港股回测系统')
    parser.add_argument('--symbol', type=str, required=True, 
                        help='股票代码 (例如: AAPL, 00001.HK)')
    parser.add_argument('--start-date', type=str, 
                        default=(datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d'),
                        help='开始日期 YYYY-MM-DD 格式')
    parser.add_argument('--end-date', type=str, default=datetime.now().strftime('%Y-%m-%d'),
                        help='结束日期 YYYY-MM-DD 格式')
    parser.add_argument('--initial-capital', type=float, default=100000.0,
                        help='回测初始资金')
    parser.add_argument('--short-window', type=int, default=20,
                        help='SMA策略短期窗口')
    parser.add_argument('--long-window', type=int, default=50,
                        help='SMA策略长期窗口')
    parser.add_argument('--no-plot', action='store_true',
                        help='禁用绘图结果')
    
    args = parser.parse_args()
    
    logger.info("启动回测系统")
    logger.info(f"股票代码: {args.symbol}")
    logger.info(f"回测期间: {args.start_date} 至 {args.end_date}")
    logger.info(f"初始资金: ¥{args.initial_capital:,.2f}")
    
    # Create strategy
    strategy = SMACrossoverStrategy(
        short_window=args.short_window,
        long_window=args.long_window
    )
    
    # Create backtest engine
    engine = BacktestEngine(
        initial_capital=args.initial_capital
    )
    
    # Run backtest
    logger.info("运行回测...")
    results = engine.run_backtest(
        strategy=strategy,
        symbol=args.symbol,
        start_date=args.start_date,
        end_date=args.end_date
    )
    
    if not results:
        logger.error("回测未能产生结果")
        return
    
    # Analyze performance
    analyzer = PerformanceAnalyzer()
    report = analyzer.generate_report(results)
    print(report)
    
    # Plot performance (if enabled and plotting is available)
    if not args.no_plot:
        logger.info("生成性能图表...")
        analyzer.plot_performance(results)
    
    logger.info("回测完成")

if __name__ == "__main__":
    main()