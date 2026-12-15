from db import get_conn

# транкейтнуть табличку
# агрегаты по дням
# для более простой визуализации - сорт по дате
# а втомато м заполнить время обновления
# в вывод словарик по фитрине

def  build_mart() -> dict:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE mart.daily_orders")
            cur.execute(
                """
                INSERT INTO mart.daily_orders
                    (order_date
                    , total_orders
                    , paid_orders
                    , pending_orders
                    , cancelled_orders
                    , total_amount
                    , paid_amount
                    , avg_check
                    , updated_at
                    )
                SELECT
                    order_date
                    , COUNT(*)
                    , COUNT(*) FILTER (WHERE status= 'paid')
                    , COUNT(*) FILTER (WHERE status= 'pending')
                    , COUNT(*) FILTER (WHERE status= 'cancelled')
                    , SUM(amount)
                    , SUM(amount) FILTER (WHERE status= 'paid')
                    , AVG(amount)
                    , NOW()
                FROM ods.orders
                GROUP BY order_date
                ORDER BY order_date
                """
            )
            conn.commit()

            cur.execute("SELECT COUNT(*) FROM mart.daily_orders")
            rows= cur.fetchone()[0]

    return    {"mart_rows": rows}