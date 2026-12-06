USE stock_analysis;
SELECT asset_type,COUNT(*),SUM(trading_records),AVG(return_pct) FROM stock_performance GROUP BY asset_type;
SELECT * FROM stock_performance WHERE ticker='ko' AND asset_type='Stocks';
