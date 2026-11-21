"""Load the per-ticker Spark CSV into the class server's MySQL database."""

from pathlib import Path

from pyspark.sql import SparkSession


def main():
    spark = SparkSession.builder.appName("Load stock performance into MySQL").getOrCreate()
    try:
        url = "jdbc:mysql://127.0.0.1:3306/stock_analysis"
        table = "stock_performance"
        connection = {"user": "root", "driver": "com.mysql.cj.jdbc.Driver"}

        stored = spark.read.jdbc(url, table, properties=connection)
        existing = stored.count()
        if existing:
            raise SystemExit(f"The table already has {existing} rows. Stopping before import.")

        repo = Path(__file__).resolve().parents[1]
        path = repo / "output/stock_performance/part-*.csv"
        schema = """
            asset_type STRING, ticker STRING, first_date DATE, last_date DATE,
            first_close DOUBLE, last_close DOUBLE, lowest_low DOUBLE,
            highest_high DOUBLE, avg_volume DOUBLE, trading_records BIGINT,
            return_pct DOUBLE
        """
        results = spark.read.csv(str(path), schema=schema, header=True, mode="FAILFAST")
        csv_rows = results.count()
        if csv_rows == 0:
            raise SystemExit("The CSV contains no data rows.")

        # Write the small summary in one JDBC transaction.
        results.coalesce(1).write.jdbc(url, table, mode="append", properties=connection)
        mysql_rows = stored.count()
        print(f"Spark CSV rows: {csv_rows} | MySQL rows: {mysql_rows}")
        if mysql_rows != csv_rows:
            raise SystemExit("The MySQL row count differs from the Spark CSV row count.")

        stored.filter("asset_type = 'Stocks' AND ticker = 'ko'").selectExpr(
            "ticker", "trading_records", "round(return_pct, 2) AS return_pct"
        ).show()
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
