import os
import psycopg2
def get_conn():
    return  psycopg2.connect(
                            host= os.getenv("PGHOST","postgres"),
                            port= int(os.getenv("PGPORT","5432")),
                            dbname= os.getenv("PGDATABASE","airflow"),
                            user= os.getenv("PGUSER","airflow"),
                            password= os.getenv("PGPASSWORD","airflow"),
                            )