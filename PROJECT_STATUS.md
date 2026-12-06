# Project status
CS179G Group 8 historical stock market analyzer. Requirements: >=500 MB dataset, Spark distributed analysis, database storage, web interface reading database, combined Parts 1–3 PDF and source ZIP excluding raw dataset.
## Completed
Spark summary export: 8507 tickers (7163 stocks, 1344 ETFs), 17453243 daily records. Static dashboard and descriptive findings. MySQL schema, JDBC loader, Flask API, Docker configuration and CI added on mysql-integration. GitHub Actions MySQL integration test succeeded for 9eff989272da55c6c3290ad7542ba1c18f939927.
## Server observations
class-148 shared account. ~/CS179-Project-Agora clean on Agora branch; archive symlink points to ~/CS179-Project/archive. ~/mysql contains data, logs, mysql.pid, mysql.sock, mysql.sock.lock. No mysqld process seen. Existing loader and JDBC jar present. Database contents and startup procedure not verified.
## Next tasks
1. Inspect existing server environment, MySQL executable/config/logs and permissions; safely reuse database if available.
2. Separate integration checkout; configure Python environment and database connection without exposing secrets. Existing server may use nondefault port/socket; adapt app if needed.
3. Verify database count and record sum, run Flask, forward port 5000 and verify browser shows MySQL source, search/filter/comparison/findings. Capture genuine screenshots.
4. Evaluate original hypotheses using daily data if available: unusually busy trading days vs absolute daily price change; paired stocks' daily swings in 2008 vs 2013. Document methods/results and limitations.
5. Update status with evidence, then revise combined report, confirm contributions, package source ZIP excluding raw data. Do not merge main without approval.
