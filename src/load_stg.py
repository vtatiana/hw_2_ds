import csv
from pathlib import Path
from db import get_conn

def  load_stg(csv_path:str,batch_id:str) -> int:
    rows= []
    with open(csv_path,newline= "",encoding= "utf-8") as f:
        reader= csv.DictReader(f)
        for  r in reader:
            rows.append((
                        batch_id,
                        r["order_id"],
                        r["customer_id"],
                        r["order_date"],
                        r["amount"],
                        r["status"],
                        ))
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO stg.orders
                    (batch_id, order_id, customer_id, order_date, amount, status)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                rows,
            )
            conn.commit()
    return     len(rows)