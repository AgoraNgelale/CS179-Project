USE stock_analysis;

SELECT asset_type, COUNT(*) AS tickers_loaded
FROM stock_performance
GROUP BY asset_type
ORDER BY asset_type;

SELECT ticker, trading_records, ROUND(return_pct, 2) AS return_pct
FROM stock_performance
WHERE asset_type = 'Stocks' AND ticker = 'ko';
