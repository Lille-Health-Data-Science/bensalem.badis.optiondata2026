#!/usr/bin/env bash
# Relit tout de suite dags/ et affiche les erreurs d'import, sans attendre l'interface.
set -euo pipefail
cd "$(dirname "$0")"
source airflow_env.sh
python - <<'PY'
import importlib.util, pathlib, traceback
for f in sorted(pathlib.Path("dags").glob("*.py")):
    try:
        spec = importlib.util.spec_from_file_location(f.stem, f)
        spec.loader.exec_module(importlib.util.module_from_spec(spec))
        print(f"{f} : aucune erreur à l'import")
    except Exception as e:
        print(f"ERREUR dans {f} :")
        print("".join(traceback.format_exception_only(type(e), e)).strip())
PY
airflow dags reserialize >/dev/null 2>&1 && echo "Dossier dags/ relu : rechargez la page d'Airflow." || true
