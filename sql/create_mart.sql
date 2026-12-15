/*
содаём отдельную схему для витрин
ключч по дате
предполагаем за день есть хотя бы один заказ
и добавим время обновления для проверки

*/


CREATE SCHEMA IF NOT EXISTS mart;

CREATE TABLE IF NOT EXISTS mart.daily_orders (
                                                order_date   DATE PRIMARY KEY,
                                                total_orders   INT NOT NULL,
                                                paid_orders   INT NOT NULL,
                                                pending_orders   INT NOT NULL,
                                                cancelled_orders   INT NOT NULL,
                                                total_amount   NUMERIC(15,2) NOT NULL,
                                                paid_amount   NUMERIC(15,2) NOT NULL,
                                                avg_check   NUMERIC(15,2) NOT NULL,
                                                updated_at   TIMESTAMP NOT NULL DEFAULT NOW()
                                             );