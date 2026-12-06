import os,csv,io
from pathlib import Path
from flask import Flask,Response,send_from_directory,request
import mysql.connector
app=Flask(__name__)
root=Path(__file__).resolve().parent
@app.get("/")
def index():
    return send_from_directory(root,"index.html")
@app.get("/benchmark_results.csv")
def benchmark():
    return send_from_directory(root,"benchmark_results.csv")
@app.get("/api/performance.csv")
def performance():
    try:
        with mysql.connector.connect(host=os.getenv("MYSQL_HOST","127.0.0.1"),user=os.getenv("MYSQL_USER","stockapp"),password=os.environ["MYSQL_PASSWORD"],database="stock_analysis") as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM stock_performance WHERE LOCATE(%s,ticker)>0 AND (%s='' OR asset_type=%s) ORDER BY asset_type,ticker",(request.args.get("ticker",""),request.args.get("asset_type",""),request.args.get("asset_type","")))
                out=io.StringIO()
                w=csv.writer(out)
                w.writerow(cur.column_names)
                w.writerows(cur)
        return Response(out.getvalue(),mimetype="text/csv")
    except (mysql.connector.Error,KeyError):
        app.logger.exception("Database unavailable")
        return Response("Database unavailable",status=503)
if __name__=="__main__":
    app.run(port=5000)
