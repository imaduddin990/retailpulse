import os, subprocess
from airflow.decorators import dag, task
from airflow.sensors.external_task import ExternalTaskSensor
from pendulum import datetime
from common import DEFAULT_ARGS, failure_alert

@dag(schedule="@daily", start_date=datetime(2026,8,1,tz="UTC"), catchup=False, default_args=DEFAULT_ARGS, on_failure_callback=failure_alert, tags=["retailpulse","transform"])
def transform_and_publish():
    source_complete = ExternalTaskSensor(task_id="source_complete", external_dag_id="extract_sources", external_task_id=None, allowed_states=["success"], failed_states=["failed"], mode="reschedule", poke_interval=30)
    @task
    def dbt_staging():
        env = os.environ | {"DBT_PROFILES_DIR":"/opt/retailpulse/dbt", "DBT_HOST":"postgres"}
        subprocess.run(["dbt","build","--select","staging"], cwd="/opt/retailpulse/dbt", env=env, check=True)
    @task
    def anomaly_gate():
        from ingestion.quality import assert_order_volume_not_collapsed
        assert_order_volume_not_collapsed()
    @task
    def dbt_marts():
        env = os.environ | {"DBT_PROFILES_DIR":"/opt/retailpulse/dbt", "DBT_HOST":"postgres"}
        subprocess.run(["dbt","build","--select","marts"], cwd="/opt/retailpulse/dbt", env=env, check=True)
    source_complete >> dbt_staging() >> anomaly_gate() >> dbt_marts()
transform_and_publish()
