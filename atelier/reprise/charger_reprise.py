"""Reprise : remplit l'index brut avec le lot commun, pour faire les parties C et D sans la partie B.

Lancer depuis le dossier atelier/ :  python reprise/charger_reprise.py
Pensez à mettre SOURCE = "reprise" dans d_cohorte.py.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from opensearchpy import helpers          # noqa: E402

from commun import INDEX_BRUT, JOURS, MAPPING_BRUT, REPRISE, client   # noqa: E402

os_ = client()
if os_.indices.exists(index=INDEX_BRUT):
    os_.indices.delete(index=INDEX_BRUT)
os_.indices.create(index=INDEX_BRUT, body=MAPPING_BRUT)
base = {}
for jour in JOURS:
    documents = json.loads((REPRISE / "jours" / f"{jour}.json").read_text(encoding="utf-8"))["documents"]
    for d in documents:
        base[d["id"]] = d
    for d in documents:
        if d["remplace"]:
            base.pop(d["remplace"], None)
helpers.bulk(os_, ({"_index": INDEX_BRUT, "_id": d["id"], "_source": d} for d in base.values()), refresh=True)
print(os_.count(index=INDEX_BRUT)["count"], "documents du lot de reprise dans", INDEX_BRUT)
