from datetime import timedelta
from airflow.models import Variable
from airflow.utils.email import send_email

DEFAULT_ARGS = {"owner":"retailpulse", "retries":2, "retry_delay":timedelta(minutes=1), "retry_exponential_backoff":True}
def failure_alert(context):
    """Optional webhook endpoint; always leaves a rich Airflow task log."""
    url = Variable.get("retailpulse_alert_webhook", default_var="")
    if url:
        import requests
        requests.post(url, json={"text":f"RetailPulse failed: {context['task_instance']}"}, timeout=5).raise_for_status()
