from db import get_conn
#  тесты по сборке витрины


def  run_mart_quality() -> dict:
    res= {}
    with get_conn() as conn:
        with conn.cursor() as cur:
            #  ключ уникальный
            cur.execute("SELECT COUNT(*)- COUNT(DISTINCT order_date) FROM mart.daily_orders")
            dup= cur.fetchone()[0]
            if dup> 0:
                raise ValueError(f"дубли  {dup}")
            res["unique_order_date"]= "ok"
            #  предусмотренные поля не пустые
            cur.execute(
                       "SELECT COUNT(*) FROM mart.daily_orders WHERE total_orders IS NULL OR total_amount IS NULL"
            )
            nulls= cur.fetchone()[0]
            if nulls > 0:
                raise ValueError(f"пустые ключевые поля {nulls}")
            res["not_null"]= "ok"
            #  не потерялись ли строки просле  ODS
            cur.execute("SELECT COALESCE(SUM(total_amount),0) FROM mart.daily_orders")
            mart_total= cur.fetchone()[0]
            cur.execute("SELECT COALESCE(SUM(amount),0) FROM ods.orders")
            ods_total= cur.fetchone()[0]
            if mart_total!= ods_total:
                raise ValueError(f"сумма в витрине {mart_total} НЕ РАВНА ODS {ods_total}")
            res["sum_reconciles"]= "ok"
            cur.execute("SELECT COALESCE(SUM(total_orders), 0) FROM mart.daily_orders")
            mart_cnt= cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM ods.orders")
            ods_cnt= cur.fetchone()[0]
            if mart_cnt!= ods_cnt:
                raise ValueError(f"КОЛ-ВО заказов в витрине {mart_cnt}  НЕ РАВНо ODS {ods_cnt}")
            res["count_reconciles"]= "ok"

    return  res