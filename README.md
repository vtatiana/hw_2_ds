# ДЗ2. ETL-пайплайн заказов в Apache Airflow

## Задача и данные
пайплайн для заказов интернет-магазина.
загрузка из CSV файлика, очистка и проверка качества. 
Стек-Apache Airflow 2.10.4 (!), PostgreSQL 16
## Структура репозитория

```text
hw_2_ds/
├── dags/
│   └── orders_pipeline.py
├── src/
│   ├── db.py
│   ├── load_stg.py
│   ├── transform_ods.py
│   └── quality.py
├── sql/
│   └── init_schema.sql
├── sample_data/
│   ├── batch_001.csv
│   └── batch_002.csv
├── evidence/
│   ├── tv_db_4.png
│   ├── tv_full_db_3.png
│   ├── tv_graph_evidence_1.png
│   ├── tv_init_run_2.png
│   └── tv_secondary_run_2.png
├── .env.example
├── .gitignore
├── conf.json
├── docker-compose.yml
├── README.md
└── requirements.txt
```


## Архитектура слоёв
**staging** - сырые данные из источника
- table: `stg.orders`
- colimns: `stg_id` (PK), `batch_id`, `loaded_at`, `order_id`, `customer_id`, `order_date`, `amount`, `status` - текст 
- granularity: один к одному - не уникальные
- UUPD: append-only (накопление истории)

**operational data store** -у же очищенные данные
- table: `ods.orders`
- colimns: `order_id` (PK), `customer_id` (int), `order_date` (date), `amount` (numeric), `status` (text), `updated_at`
- granularity: один к одиному - уникальный
- UUPD: upsert по `order_id`

**схема:** `CSV → [load_stg] → stg.orders → [transform_ods] → ods.orders → [quality_checks]`

## инкрементальная загрузка
после первой загрузки обрабатываются только новые пакеты по `batch_id`. Прогресс кладётся в таблице `etl_state`б`last_batch_id`
Вставляются новые данные вставляютс, перезапись upsert, повторный запуск НЕ создаёт повторов - на 2м скрине в evidence inserted: 0

## проверки `quality_checks` 
- уникальность `order_id` в ODS -unique
- заполненность `customer_id` и `status` - not null
- status только из списка `paid`,`pending`,`cancelled` - allowed values

## запуск
docker compose up -d
docker compose exec airflow-webserver airflow users create --username airflow --firstname Admin --lastname Admin --role Admin --email admin@example.com --password airflow
Get-Content sql/init_schema.sql | docker compose exec -T postgres psql -U airflow -d airflow


http://localhost:8080 
, логин/пароль - airflow
Запуск DAG orders_pipeline по условию - 
batch_001— первая загрузка
batch_002— инкремент

## evidence
Скриншоты в папке evidence/:
tv_graph_evidence_1.png— успешный прогон, граф
tv_init_run_2.png— лог первого запуска, проверки качва и inserted: 5
tv_secondary_run_2.png— лог повторного запуска  -inserted: 0
tv_full_db_3.png— данные в ODS
tv_db_4.png — накопление пакетов в STG


## не без проблем

сначала использовалась версия 3.x, но в ней сломалась команда создания пользователя, отсутствует нужный компонент dag-processor -Ю переход на версию Airflow 2.10.4
