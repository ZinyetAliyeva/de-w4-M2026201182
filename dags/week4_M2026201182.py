"""Airflow 2.10 DAG for the seven-day November backfill."""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from airflow import DAG
from airflow.operators.python import PythonOperator

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.extract import extract
from src.transform import transform
from src.load import load

with DAG(
    dag_id="week4_M2026201182",
    description="Week 4 personalized unreliable API pipeline",
    start_date=datetime(2026, 11, 1, tzinfo=timezone.utc),
    end_date=datetime(2026, 11, 7, tzinfo=timezone.utc),
    schedule="@daily",
    catchup=True,
    max_active_runs=1,
    default_args={"owner": "ZinyetAliyeva", "retries": 2,
                  "retry_delay": timedelta(seconds=30), "retry_exponential_backoff": True},
    tags=["week4", "M2026201182"],
) as dag:
    extract_task = PythonOperator(task_id="extract", python_callable=extract,
                                  op_kwargs={"day": "{{ ds }}"}, do_xcom_push=False)
    transform_task = PythonOperator(task_id="transform", python_callable=transform,
                                    op_kwargs={"day": "{{ ds }}"}, do_xcom_push=False)
    load_task = PythonOperator(task_id="load", python_callable=load,
                               op_kwargs={"day": "{{ ds }}"}, do_xcom_push=False)
    extract_task >> transform_task >> load_task
