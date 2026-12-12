"""Outils communs de l'atelier (fournis, rien à compléter ici)."""
import json
import os
from pathlib import Path

RACINE = Path(__file__).resolve().parent
DONNEES = Path(os.environ.get("ATELIER_DONNEES", RACINE / "donnees"))     # vos exports FHIR
REPRISE = RACINE / "reprise"                                              # fichiers de reprise (voir SUJET.md)
TRAVAIL = Path(os.environ.get("ATELIER_TRAVAIL", RACINE / "travail"))     # fichiers intermédiaires (non rendus)
RENDU = Path(os.environ.get("ATELIER_RENDU", RACINE / "rendu"))           # ce qui est noté
JOURS = ["2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04"]
SERVICES = ["Cardiologie", "Endocrinologie", "Néphrologie", "Pneumologie", "Neurologie", "Urgences", "Gériatrie",
            "Médecine interne"]
OPENSEARCH_URL = os.environ.get("OPENSEARCH_URL", "http://localhost:9200")
INDEX_BRUT = "cr_brut"

# Mapping de l'index brut (partie B) : analyseur standard, aucun réglage linguistique
MAPPING_BRUT = {
    "settings": {"number_of_shards": 1, "number_of_replicas": 0},
    "mappings": {"properties": {
        "id": {"type": "keyword"}, "patient_id": {"type": "keyword"}, "service": {"type": "keyword"},
        "type_code": {"type": "keyword"}, "date": {"type": "date"}, "age": {"type": "integer"},
        "sexe": {"type": "keyword"}, "texte": {"type": "text"}, "remplace": {"type": "keyword"},
    }},
}


def client():
    """Client OpenSearch (la sécurité est désactivée dans l'installation de l'atelier)."""
    from opensearchpy import OpenSearch
    return OpenSearch(OPENSEARCH_URL, timeout=60)


def enregistrer(partie: str, valeurs: dict):
    """Écrit vos résultats dans rendu/reponses.json (c'est ce fichier qui est noté) et les affiche."""
    RENDU.mkdir(parents=True, exist_ok=True)
    fichier = RENDU / "reponses.json"
    reponses = json.loads(fichier.read_text(encoding="utf-8")) if fichier.exists() else {}
    reponses.setdefault(partie, {}).update(valeurs)
    fichier.write_text(json.dumps(reponses, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"--- Partie {partie} : enregistré dans rendu/reponses.json")
    for k, v in valeurs.items():
        print(f"    {k} = {v}")


def lire_ndjson(chemin) -> list:
    return [json.loads(l) for l in Path(chemin).read_text(encoding="utf-8").splitlines() if l.strip()]


def ecrire_ndjson(chemin, lignes):
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lignes), encoding="utf-8")
