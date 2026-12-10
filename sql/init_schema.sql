CREATE SCHEMA IF NOT EXISTS stg;
CREATE SCHEMA IF NOT EXISTS ods;
CREATE TABLE IF NOT EXISTS stg.orders (
                                        stg_id        BIGSERIAL PRIMARY KEY,
                                        batch_id      TEXT        NOT NULL,
                                        loaded_at     TIMESTAMP   NOT NULL DEFAULT NOW(),
                                        order_id      TEXT,
                                        customer_id   TEXT,
                                        order_date    TEXT,
                                        amount        TEXT,
                                        status        TEXT
);
CREATE INDEX IF NOT EXISTS idx_stg_orders_batch ON stg.orders(batch_id);
CREATE INDEX IF NOT EXISTS idx_stg_orders_order_id ON stg.orders(order_id);
CREATE TABLE IF NOT EXISTS ods.orders (
                                        order_id   INTEGER   PRIMARY KEY,
                                        customer_id   INTEGER   NOT NULL,
                                        order_date   DATE   NOT NULL,
                                        amount   NUMERIC(12, 2)  NOT NULL,
                                        status   TEXT  NOT NULL,
                                        updated_at   TIMESTAMP   NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS public.etl_state (
                                            pipeline   TEXT PRIMARY KEY,
                                            last_batch_id  TEXT,
                                            updated_at   TIMESTAMP NOT NULL DEFAULT NOW()
);