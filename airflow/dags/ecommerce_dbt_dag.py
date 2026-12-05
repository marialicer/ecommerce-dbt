from datetime import datetime
from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator

PROJ = "cd /opt/airflow/ecommerce-dbt"
DBT = "/home/airflow/dbt_venv/bin/dbt"
PROFILES = "--profiles-dir /opt/airflow/dbt_profiles"

with DAG(
    dag_id="ecommerce_dbt",
    schedule="@daily",
    start_date=datetime(2026, 12, 1),
    catchup=False,
) as dag:
    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"{PROJ} && {DBT} build {PROFILES}",
    )

    dbt_docs = BashOperator(
        task_id="dbt_docs_generate",
        bash_command=f"{PROJ} && {DBT} docs generate {PROFILES}",
    )

    dbt_build >> dbt_docs