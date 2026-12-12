# Réglages Airflow de l'atelier. À charger dans un terminal avec :  source airflow_env.sh
_AT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PATH="$_AT/.venv-airflow/bin:$PATH"
export AIRFLOW_HOME="$_AT/.airflow"
export AIRFLOW__CORE__DAGS_FOLDER="$_AT/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__CORE__SIMPLE_AUTH_MANAGER_ALL_ADMINS=True
export AIRFLOW__DAG_PROCESSOR__REFRESH_INTERVAL=20
unset _AT
