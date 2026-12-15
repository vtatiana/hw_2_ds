import sys
from datetime import datetime

from airflow.decorators import dag, task

sys.path.insert(0, "/opt/airflow/src")

from load_stg import load_stg
from transform_ods import transform_to_ods
from quality import run_quality_checks
from build_mart import build_mart
from quality_mart import run_mart_quality

DEFAULT_ARGS = {
                "owner": "student",
                "retries": 1,
                "retry_delay": 30,
}


@dag(
    dag_id= "orders_pipeline",
    description= "ETL заказов:CSV-> STG-> ODS-> витрина mart, финальные проверки",
    schedule= None,
    start_date= datetime(2026, 12, 1),
    catchup= False,
    default_args= DEFAULT_ARGS,
    tags= ["hw_2", "hw_3", "orders"],
)
def orders_pipeline():

    @task
    def load_to_stg_task(**context) -> dict:
        conf= context["dag_run"].conf or {}
        batch_id= conf.get("batch_id", "batch_001")
        file_name= conf.get("file_name", f"{batch_id}.csv")
        path= f"/opt/airflow/sample_data/{file_name}"
        n= load_stg(path, batch_id)
        return {"batch_id": batch_id, "rows_loaded": n}

    @task
    def transform_task(stg_result: dict) -> dict:
        res= transform_to_ods()
        return {**stg_result, **res}

    @task
    def quality_task(transform_result: dict) -> dict:
        res= run_quality_checks()
        return {**transform_result, **res}

    @task
    def refresh_mart_task(quality_result: dict) -> dict:
        res= build_mart()
        return {**quality_result, **res}

    @task
    def mart_quality_task(mart_result: dict) -> dict:
        res= run_mart_quality()
        return {**mart_result, **res}

    stg= load_to_stg_task()
    ods= transform_task(stg)
    q= quality_task(ods)
    mrt= refresh_mart_task(q)
    mqt= mart_quality_task(mrt)

orders_pipeline()