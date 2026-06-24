FROM apache/airflow:2.9.3-python3.12

USER root
COPY --chown=airflow:root ../backend /opt/modelpulse-backend
USER airflow

RUN pip install --no-cache-dir -e /opt/modelpulse-backend

COPY --chown=airflow:root dags /opt/airflow/dags
