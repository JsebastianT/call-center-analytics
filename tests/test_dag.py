"""DAG integrity checks. Skipped when Apache Airflow is not installed."""

from pathlib import Path

import pytest

pytest.importorskip("airflow")

from airflow.models import DagBag  # noqa: E402

DAGS_DIR = Path(__file__).resolve().parents[1] / "dags"


@pytest.fixture(scope="module")
def dagbag():
    return DagBag(dag_folder=str(DAGS_DIR), include_examples=False)


def test_dags_import_without_errors(dagbag):
    assert dagbag.import_errors == {}


def test_daily_dag_structure(dagbag):
    dag = dagbag.get_dag("call_center_daily")

    assert dag is not None
    assert set(dag.task_ids) == {"extract_and_load", "check_volume", "dbt_build"}
    assert dag.get_task("dbt_build").upstream_task_ids == {"check_volume"}
    assert dag.max_active_runs == 1
