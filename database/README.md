# Stock performance in MySQL

Isaac set up the MySQL table, loaded Spark's per-ticker summaries through JDBC, and verified a stored result on the group server. Each row represents one ticker and asset type over its available trading history. The composite primary key is `(asset_type, ticker)`. The [table definition](stock_performance_schema.sql) gives all eleven columns and their types.

```text
Daily stock and ETF files → spark_analysis.py → output/stock_performance/
    → load_stock_performance.py → JDBC → stock_analysis.stock_performance
```

## Verify the existing group database

From the repository root on the group server, run:

```bash
mysql -h 127.0.0.1 -u root < database/verify.sql
```

The first query counts rows by asset type. For comparison, the CSV in this repository contains 7,163 stock summaries and 1,344 ETF summaries, or 8,507 unique pairs in total. The second query reproduces the check below. MySQL returned 12,075 trading records and a 6,572.4% closing-price increase for `ko`, matching the Spark output after rounding.

The following table transcribes the result from the original MySQL screenshot retained for the course report.

| ticker | trading_records | return_pct |
| --- | ---: | ---: |
| ko | 12075 | 6572.4 |

## Reproduce the load with an empty table

Run the following from the repository root on the group server. Start the initialized MySQL service with `cs179g_db_start` if it is stopped. For a fresh class account, the course's one-time initialization command is `cs179g_initdb`. The shared database used for the screenshot has already been initialized.

```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda activate spark_env
mysql -h 127.0.0.1 -u root < database/stock_performance_schema.sql
```

The loader uses MySQL Connector/J 8.3.0. If the JAR is missing, download it once:

```bash
mkdir -p ~/mysql-connector
wget -O ~/mysql-connector/mysql-connector-j-8.3.0.jar \
  https://repo.maven.apache.org/maven2/com/mysql/mysql-connector-j/8.3.0/mysql-connector-j-8.3.0.jar
```

The loader reads the committed Spark CSV parts in this checkout. For a new analysis run, `spark_analysis.py` produces the same output directory. Run:

```bash
spark-submit --master 'local[2]' \
  --jars ~/mysql-connector/mysql-connector-j-8.3.0.jar \
  database/load_stock_performance.py
```

The loader stops before writing if the destination already contains rows. After a fresh load it compares the Spark and MySQL counts and displays the `ko` record. To record the installed versions for the report, run:

```bash
python --version
python -c "import pyspark; print('PySpark', pyspark.__version__)"
mysql -h 127.0.0.1 -u root -e "SELECT VERSION() AS mysql_version;"
```
