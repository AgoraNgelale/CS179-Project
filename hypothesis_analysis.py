import argparse
import json
from pathlib import Path
from pyspark.sql import SparkSession, functions as F, Window

p = argparse.ArgumentParser()
p.add_argument("stocks")
p.add_argument("--output", default="hypothesis_results.json")
args = p.parse_args()
spark = SparkSession.builder.appName("MarketScope hypotheses").getOrCreate()
spark.sparkContext.setLogLevel("WARN")
schema = "Date STRING, Open DOUBLE, High DOUBLE, Low DOUBLE, Close DOUBLE, Volume DOUBLE, OpenInt DOUBLE"
raw = spark.read.option("header", True).schema(schema).csv(args.stocks + "/*.txt")
d = raw.select(F.regexp_extract(F.input_file_name(), r"([^/]+)\.us\.txt$", 1).alias("ticker"),
    F.to_date("Date").alias("date"), F.col("Close").alias("close"), F.col("Volume").alias("volume"))
d = d.filter((F.col("ticker") != "") & F.col("date").isNotNull() & (F.col("close") > 0))
w = Window.partitionBy("ticker").orderBy("date")
d = d.withColumn("prev", F.lag("close").over(w)).withColumn("move", F.abs((F.col("close") / F.col("prev") - 1) * 100))
d = d.filter(F.col("move").isNotNull()).cache()
v = d.filter(F.col("volume") > 0).withColumn("avg_volume", F.avg("volume").over(Window.partitionBy("ticker")))
v = v.withColumn("busy", F.col("volume") >= 2 * F.col("avg_volume"))
a = v.groupBy("ticker").agg(
    F.avg(F.when(F.col("busy"), F.col("move"))).alias("busy"),
    F.avg(F.when(~F.col("busy"), F.col("move"))).alias("normal"),
    F.sum(F.when(F.col("busy"), 1).otherwise(0)).alias("busy_days"),
    F.sum(F.when(~F.col("busy"), 1).otherwise(0)).alias("normal_days"))
a = a.filter((F.col("busy_days") >= 5) & (F.col("normal_days") >= 20))
h1 = a.agg(F.count("*").alias("matched_stocks"), F.avg("busy").alias("busy_mean_pct"),
    F.avg("normal").alias("normal_mean_pct"), F.sum("busy_days").alias("busy_days"),
    F.sum("normal_days").alias("normal_days"),
    F.sum(F.when(F.col("busy") > F.col("normal"), 1).otherwise(0)).alias("stocks_supporting")).first().asDict()
b = d.withColumn("year", F.year("date")).filter(F.col("year").isin(2008, 2013))
b = b.groupBy("ticker").agg(
    F.avg(F.when(F.col("year") == 2008, F.col("move"))).alias("y2008"),
    F.avg(F.when(F.col("year") == 2013, F.col("move"))).alias("y2013"),
    F.sum(F.when(F.col("year") == 2008, 1).otherwise(0)).alias("n2008"),
    F.sum(F.when(F.col("year") == 2013, 1).otherwise(0)).alias("n2013"))
b = b.filter((F.col("n2008") >= 100) & (F.col("n2013") >= 100))
h2 = b.agg(F.count("*").alias("matched_stocks"), F.avg("y2008").alias("mean_2008_pct"),
    F.avg("y2013").alias("mean_2013_pct"), F.sum("n2008").alias("days_2008"),
    F.sum("n2013").alias("days_2013"),
    F.sum(F.when(F.col("y2008") > F.col("y2013"), 1).otherwise(0)).alias("stocks_supporting")).first().asDict()
result = {"volume": h1, "volatility": h2, "method": "Equal-weighted per-stock mean absolute close-to-close percentage returns. Busy volume >= 2x mean positive volume on valid return days; >=5 busy and >=20 other days. Year comparison requires >=100 returns in each year. Previous observed close may precede a trading gap. Descriptive association, not causation."}
out = json.dumps(result, indent=2)
Path(args.output).write_text(out + "\n")
print(out)
d.unpersist()
spark.stop()
