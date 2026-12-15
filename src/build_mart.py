# from db import get_conn

# # транкейтнуть табличку
# # агрегаты по дням
# # для более простой визуализации - сорт по дате
# # а втомато м заполнить время обновления
# # в вывод словарик по фитрине

# def  build_mart() -> dict:
#     with get_conn() as conn:
#         with conn.cursor() as cur:
#             cur.execute("TRUNCATE TABLE mart.daily_orders")
#             cur.execute(
#                 """
#                 INSERT INTO mart.daily_orders
#                     (order_date
#                     , total_orders
#                     , paid_orders
#                     , pending_orders
#                     , cancelled_orders
#                     , total_amount
#                     , paid_amount
#                     , avg_check
#                     , updated_at
#                     )
#                 SELECT
#                     order_date
#                     , COUNT(*)
#                     , COUNT(*) FILTER (WHERE status= 'paid')
#                     , COUNT(*) FILTER (WHERE status= 'pending')
#                     , COUNT(*) FILTER (WHERE status= 'cancelled')
#                     , SUM(amount)
#                     , SUM(amount) FILTER (WHERE status= 'paid')
#                     , AVG(amount)
#                     , NOW()
#                 FROM ods.orders
#                 GROUP BY order_date
#                 ORDER BY order_date
#                 """
#             )
#             conn.commit()

#             cur.execute("SELECT COUNT(*) FROM mart.daily_orders")
#             rows= cur.fetchone()[0]

#     return    {"mart_rows": rows}   


from db import get_conn

# считаем свежие агрегаты из ODS
# читаем, что уже лежит в витрине
# для каждого дня: нет в витрине - INSERT, изменился - UPDATE, совпал - не трогаем
# обновляем время только у затронутых строк
# в вывод словарик: сколько всего строк, сколько вставлено, сколько обновлено

def  build_mart() -> dict:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                      order_date
                      , COUNT(*)
                      , COUNT(*) FILTER (WHERE status= 'paid')
                      , COUNT(*) FILTER (WHERE status= 'pending')
                      , COUNT(*) FILTER (WHERE status= 'cancelled')
                      , SUM(amount)
                      , SUM(amount) FILTER (WHERE status= 'paid')
                      , AVG(amount)
                FROM ods.orders
                GROUP BY order_date
                ORDER BY order_date
                """
            )
            fresh= cur.fetchall()
            cur.execute(
                """
                SELECT 
                      order_date
                      , total_orders
                      , total_amount
                FROM mart.daily_orders
                """
            )
            existing= {r[0]: (r[1], r[2]) for r in cur.fetchall()}
            ins= 0
            upd= 0
            for  row in fresh:
                dt, tot, paid, pend, canc, tot_amt, paid_amt, avg_ch= row
                old= existing.get(dt)
                if old is None:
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
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
                        """,
                        (dt, tot, paid, pend, canc, tot_amt, paid_amt, avg_ch),
                    )
                    ins+= 1
                elif old[0]!= tot or old[1]!= tot_amt:
                    cur.execute(
                        """
                        UPDATE mart.daily_orders
                        SET total_orders = %s
                            , paid_orders = %s
                            , pending_orders = %s
                            , cancelled_orders = %s
                            , total_amount = %s
                            , paid_amount = %s
                            , avg_check = %s
                            , updated_at = NOW()
                        WHERE order_date = %s
                        """,
                        (tot, paid, pend, canc, tot_amt, paid_amt, avg_ch, dt),
                    )
                    upd+= 1
            conn.commit()
            cur.execute("SELECT COUNT(*) FROM mart.daily_orders")
            rows= cur.fetchone()[0]

    return    {"mart_rows":rows,"inserted":ins,"updated":upd}