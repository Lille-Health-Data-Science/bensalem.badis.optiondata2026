#!/usr/bin/env bash
# Lance Airflow (interface, scheduler...) dans ce terminal. Interface : http://localhost:8080, sans mot de passe.
# Arrêt : Ctrl+C. À lancer depuis le dossier atelier/ :  bash airflow_lancer.sh
set -euo pipefail
cd "$(dirname "$0")"
if .venv-airflow/bin/python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/api/v2/monitor/health', timeout=2)" 2>/dev/null; then
  echo "Airflow tourne déjà : http://localhost:8080"; exit 0
fi
if pgrep -f "airflow standalone" >/dev/null; then
  echo "Airflow démarre dans un autre terminal : attendez 1 à 2 minutes."
  echo "Pour repartir de zéro : pkill -f airflow, puis relancez ce script."
  exit 0
fi
source airflow_env.sh
exec airflow standalone
