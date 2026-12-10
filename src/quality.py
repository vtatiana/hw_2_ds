from db import get_conn


def  run_quality_checks() -> dict:
    results= {}
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM ods.orders")
            total= cur.fetchone()[0]
            results["total_rows"]= total

            cur.execute(
                       "SELECT COUNT(*) - COUNT(DISTINCT order_id) FROM ods.orders"
            )
            dup= cur.fetchone()[0]
            if dup> 0:
                raise ValueError(f"Найдены дубли order_id: {dup}")
            results["unique_order_id"]= "ok"

            cur.execute(
                       "SELECT COUNT(*) FROM ods.orders WHERE customer_id IS NULL OR status IS NULL"
            )
            nulls= cur.fetchone()[0]
            if nulls> 0:
                raise ValueError(f"Найдены NULL в обязательных полях: {nulls}")
            results["not_null"]= "ok"

            cur.execute(
                       "SELECT COUNT(*) FROM ods.orders WHERE status NOT IN ('paid', 'pending', 'cancelled')"
            )
            bad= cur.fetchone()[0]
            if bad> 0:
                raise ValueError(f"недопустимый статус: {bad}")
            results["status_allowed"]= "ok"

    return    results