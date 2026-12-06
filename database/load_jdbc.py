import os
from pathlib import Path
from pyspark.sql import SparkSession
spark = SparkSession.builder.appName("MySQL import").getOrCreate()
path = next((Path(__file__).resolve().parents[1]/"output/stock_performance").glob("part-*.csv"))
url = "jdbc:mysql://"+os.getenv("MYSQL_HOST","127.0.0.1")+":3306/stock_analysis"
props = dict(user=os.getenv("MYSQL_USER","stockapp"),password=os.environ["MYSQL_PASSWORD"],driver="com.mysql.cj.jdbc.Driver")
schema = "asset_type STRING,ticker STRING,first_date DATE,last_date DATE,first_close DOUBLE,last_close DOUBLE,lowest_low DOUBLE,highest_high DOUBLE,avg_volume DOUBLE,trading_records LONG,return_pct DOUBLE"
try:
    df = spark.read.option("header",True).option("mode","FAILFAST").schema(schema).csv(str(path))
    if spark.read.jdbc(url,"stock_performance",properties=props).count()==0:
        df.coalesce(1).write.jdbc(url,"stock_performance",mode="append",properties=props)
    stored = spark.read.jdbc(url,"stock_performance",properties=props)
    assert stored.count()==df.count()==8507
    assert df.exceptAll(stored.select(*df.columns)).count()==0
    stored.filter("ticker='ko' AND asset_type='Stocks'").show()
finally:
    spark.stop()
