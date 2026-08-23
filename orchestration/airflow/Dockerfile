FROM apache/airflow:2.10.5-python3.12

# dbt and Airflow have different dependency constraints. Installing dbt into a
# dedicated virtual environment keeps dbt's SQLAlchemy/Protobuf requirements
# from modifying the Airflow runtime.
USER airflow
RUN python -m venv /home/airflow/dbt-venv \
    && /home/airflow/dbt-venv/bin/pip install --no-cache-dir \
        dbt-core==1.9.0 \
        dbt-postgres==1.9.0

ENV PATH="/home/airflow/dbt-venv/bin:${PATH}"
