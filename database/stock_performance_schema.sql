CREATE DATABASE IF NOT EXISTS stock_analysis;
USE stock_analysis;

CREATE TABLE IF NOT EXISTS stock_performance (
    asset_type      VARCHAR(16) NOT NULL,
    ticker          VARCHAR(64) NOT NULL,
    first_date      DATE,
    last_date       DATE,
    first_close     DOUBLE,
    last_close      DOUBLE,
    lowest_low      DOUBLE,
    highest_high    DOUBLE,
    avg_volume      DOUBLE,
    trading_records BIGINT,
    return_pct      DOUBLE,
    PRIMARY KEY (asset_type, ticker)
) ENGINE=InnoDB;
