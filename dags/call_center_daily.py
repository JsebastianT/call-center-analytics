"""Daily call-center ELT: generate and load one day of calls, then build and test dbt models."""

from __future__ import annotations

import os
from datetime import date, datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import dag, task

DBT_DIR = os.getenv("DBT_PROJECT_DIR", "/opt/airflow/dbt")


@dag(
    dag_id="call_center_daily",
    description="Load the day's voicebot calls and rebuild the KPI marts",
    schedule="@daily",
    start_date=datetime(2026, 12, 1),
    catchup=True,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=2)},
    tags=["call-center", "dbt"],
)
def call_center_daily():
    @task
    def extract_and_load(ds: str | None = None) -> int:
        from callcenter import generate, load

        day = date.fromisoformat(ds)
        engine = load.get_engine()
        load.init_db(engine)
        return load.load_day(engine, day, generate.generate_calls(day))

    @task
    def check_volume(rows: int) -> None:
        if rows < 100:
            raise ValueError(f"Only {rows} calls loaded; expected a normal daily volume")

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"dbt build --project-dir {DBT_DIR} --profiles-dir {DBT_DIR}",
    )

    check_volume(extract_and_load()) >> dbt_build


call_center_daily()
