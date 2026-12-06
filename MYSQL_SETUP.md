# MySQL integration
Set MYSQL_ROOT_PASSWORD and MYSQL_PASSWORD in your shell. Requires Docker, Python 3.11 and Java 17.

```sh
docker compose up -d --wait
pip install -r requirements.txt
spark-submit --packages com.mysql:mysql-connector-j:8.4.0 database/load_jdbc.py
python app.py
```
Open http://127.0.0.1:5000. Run database/verify.sql in MySQL. Expected 8507 summaries and 17453243 trading records. GitHub Pages is static; Flask serves live SQL results locally.
