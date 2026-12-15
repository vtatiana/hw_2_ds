# ДЗ2. ETL-пайплайн заказов в Apache Airflow

## Задача и данные
пайплайн для заказов интернет-магазина.
загрузка из CSV файлика, очистка и проверка качества. 
Стек-Apache Airflow 2.10.4 (!), PostgreSQL 16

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


## http://localhost:8080 
, логин/пароль - airflow
Запуск DAG orders_pipeline поусловию - 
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

сначала использовалась версия 3.x, но в ней сломаласб команда создания пользователя, отсутствует нужный компонент dag-processor -Ю переход на версию Airflow 2.10.4



# ------------------------------------------
#  ДЗ3 
##  Аналитическая витрина и дашборд
## Задача
Вывести данные из ODS в витрину и дашбордд с фильтрами.
Стек: 
\Airflow - оркестрация
PostgreSQL - витрина mart.daily_orders
Metabase - дашборд

Потенциальный аотребитель - аналитик или отдел продаж
Что там можно смотреть =
- количество заказов в каждый день и общая сумма
- долю оплаченных заказов
- динамика средний чек по дням
-

## mart.daily_orders - витрина
- granularity: одна строка к одному дню  - order_date
- превичный ключ order_date 
- расчитываемые метрики
  - total_orders
  - paid_orders
  - pending_orders
  - cancelled_orders
  - total_amount
  - paid_amount 
  - avg_check (AVG)
- физическое представление - таблица в PostgreSQL, схема mart
- update - полный пересчёт при каждом запуске пайплайна TRUNCATE=>INSERT, дублей не воспроизводится

## путь данных
ODS build_mart=> mart.daily_orders=>Metabase с дашбордами

## Запуск
в папке sgl - create_mart.sql (создать витрину)
            
5 задач:
 - load_to_stg_task 
 - transform_task 
 - quality_task 
 - refresh_mart_task - build_mart.ру (наполнить витрину)
 - mart_quality_task

## автоПроверки качества создания и заполнения витрины
таск - mart_quality_task src/quality_mart.py

- unique_order_date — уникальность ключа, отсутствие дублей
- not_null — отсутствие занулений в ключевых полях
- sum_reconciles — суммы в ODS и в витрине рввны
- count_reconciles — число заказов в ODS и в витрине рввны
Если что-то не прошло - получаем ValueError
ПРотестировано в evidence, успешно ловится, после пересчёта всё возвращается в норму.

## Дашборд в Metabase
Подключение к PostgreSQL
host postgres
port 5432
db airflow
user airflow
password airflow

Три картинки:
- общая выручка  — число
- выручка по дням — бар чарт
- полная таблица расшифровка по дням, со всеми метриками
Добавлен фильтр по диапазону дат, начало start date и конец end date периода.
Так, при выборе периода 2–3 декабря агрегированная выручка = 9 099.99, график остаётся в 2 столбика, таблица - в 2 строки. полчная выручка в SQL= 5000 + 4099.99 = 9099.99 -    ОК

## evidence ДЗ3
Скриншоты:
- tv_hw3_dashboard_no_filter.png — дашборд без фильтра 
- tv_hw3_dashboard_filtered.png — дашборд с фильтром 
- tv_hw3_mart_table.png — вывод таблицы mart.daily_orders
- tv_hw3_mart_quality_ok_1.png, tv_hw3_mart_quality_ok_2.png — результаты проверок 1 - terminal, 2 - airflow.
- tv_hw3_mart_error_example.png — пример ПОЙМАННОЙ ошибки проверкой

## отлчичающиеся файлы ДЗ3 по сравнению с ДЗ2  
- dags/orders_pipeline.py — обновлён + refresh_mart_task,mart_quality_task
- src/build_mart.py — наполнение витрины
- src/quality_mart.py — проверки витрины
- sql/create_mart.sql — структура витрины
- docker-compose.yml — добавлен сервис metabase



## Дополнительно

### Инкрементальное обновление витрины 
Закомментила код для основного задания в BUILD_MART.PY,для допов написала новый.
Вместо TRUNCATE+INSERT для каждого дня проверяется, изменился ли он. Если нет - в витрине INSERT, отличаются total_orders,total_amount - UPDATE только одной строки, совпадает - не трогаем, и возвращает mart_rows, inserted, updated

Проверку можно наблюдать в evidence\evidence hw3 dop\tv_hw3_mart_updates.png. Витрина меняется, дубли не появлябтся

### Оптимизация 
На тестовои ods.orders_big на 2 млн строк запрос отбор оплаченных : SELECT COUNT(*) FROM ods.orders_big WHERE status = 'paid':
- без индекса - Parallel Seq Scan - 44.012мс
- с индексом idx_orders_big_status + ещё VACUUM ANALYZE - Parallel Index Only Scan - 17.467мс
Ускорение примерно в 2.5 раз, план сменился с полного перебора данных на чтение по индексу. Скрин evidence\evidence hw3 dop\tv_hw3_mart_index_ptimization.png