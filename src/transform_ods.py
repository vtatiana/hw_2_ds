from db import get_conn

def  get_last_batch() -> str | None:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT last_batch_id FROM etl_state WHERE pipeline= 'orders'")
            row= cur.fetchone()
            return row[0] if row else None

def  transform_to_ods() -> dict:
    last_batch= get_last_batch()
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                        """
                        WITH fresh AS (
                            SELECT DISTINCT ON (order_id)
                            order_id
                            , customer_id
                            , order_date
                            , amount
                            , status
                            FROM stg.orders
                            WHERE 
                            batch_id > COALESCE(%s, '')
                            ORDER BY order_id, stg_id DESC
                        )
                        , upserted AS (
                            INSERT INTO ods.orders
                                (order_id, customer_id, order_date, amount, status, updated_at)
                            SELECT
                                order_id::int
                                , customer_id::int
                                , order_date::date
                                , amount::numeric(12, 2)
                                , status
                                , NOW()
                            FROM fresh
                            ON CONFLICT (order_id) DO UPDATE SET
                                customer_id= EXCLUDED.customer_id,
                                order_date= EXCLUDED.order_date,
                                amount= EXCLUDED.amount,
                                status= EXCLUDED.status,
                                updated_at= NOW()
                            RETURNING (xmax= 0) AS inserted
                        )
                        SELECT COUNT(*) FILTER (WHERE inserted), COUNT(*) FILTER (WHERE NOT inserted) FROM upserted
                        """,
                (last_batch,),
            )
            inserted,updated= cur.fetchone()
            cur.execute("SELECT MAX(batch_id) FROM stg.orders")
            max_batch_row= cur.fetchone()
            max_batch= max_batch_row[0] if max_batch_row else None
            new_last_batch= max(last_batch or "", max_batch or "")
            cur.execute(
                        """
                        INSERT INTO etl_state (pipeline, last_batch_id, updated_at)
                        VALUES ('orders', %s, NOW())
                        ON CONFLICT (pipeline) DO UPDATE SET
                            last_batch_id= EXCLUDED.last_batch_id,
                            updated_at= NOW()
                        """,
                (new_last_batch,),
            )
            conn.commit()

    return    {"inserted": inserted, "updated": updated, "last_batch": new_last_batch}