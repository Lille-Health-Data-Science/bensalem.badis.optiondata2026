"""Partie C · OpenSearch : un index adapté au français médical, puis les requêtes de votre fiche de mission.

Lancer :  python c_recherche.py       (crée l'index, exécute vos requêtes, enregistre les résultats)
Si votre partie B n'a pas rempli l'index brut :  python reprise/charger_reprise.py   puis relancez ce script.
"""
from commun import INDEX_BRUT, client, enregistrer

# C1 : les paramètres de VOTRE fiche MISSION.md
INDEX_FR = None           # le nom de votre index
NOM = None                # la forme longue de votre pathologie
ABREVIATION = None
SYNONYMES = []            # une seule ligne : les formes équivalentes, séparées par des virgules
SERVICE = None            # le service de la requête Q3
DATE_SEUIL = None         # la date de la requête Q3
PHRASE = None             # la phrase à analyser

# C2 : réglages et mapping de l'index (voir le sujet : analyseurs fr_medical et fr_medical_recherche)
REGLAGES = {
    "settings": {"number_of_shards": 1, "number_of_replicas": 0, "analysis": {
        "filter": {},
        "analyzer": {},
    }},
    "mappings": {"properties": {}},
}

# C3 : les requêtes (corps JSON complets, clé "query" comprise). Voir le sujet pour l'énoncé de chacune.
Q1 = None      # match sur la forme longue
Q2 = None      # la même, en expression exacte
Q3 = None      # expression exacte + service + date, sans que le service ni la date ne modifient le score
Q4 = None      # match sur l'abréviation
Q5 = None      # expression exacte + agrégations nommées par_service, age_moyen, patients, par_jour
Q6 = None      # le compte rendu le plus récent qui contient l'expression (à date égale : plus petit identifiant)


def creer_index_fr(os_):
    """(Re)crée INDEX_FR avec vos réglages et y recopie les documents de l'index brut."""
    if os_.indices.exists(index=INDEX_FR):
        os_.indices.delete(index=INDEX_FR)
    os_.indices.create(index=INDEX_FR, body=REGLAGES)
    raise NotImplementedError("C4 : recopier les documents de l'index brut vers INDEX_FR (API _reindex), puis rafraîchir")
    return os_.count(index=INDEX_FR)["count"]


def executer():
    os_ = client()
    r = {"index_fr": INDEX_FR, "documents_brut": os_.count(index=INDEX_BRUT)["count"],
         "documents_fr": creer_index_fr(os_)}
    r["analyse"] = [t["token"] for t in os_.indices.analyze(
        index=INDEX_FR, body={"analyzer": "fr_medical", "text": PHRASE})["tokens"]]
    r["analyse_recherche"] = [t["token"] for t in os_.indices.analyze(
        index=INDEX_FR, body={"analyzer": "fr_medical_recherche", "text": ABREVIATION})["tokens"]]
    r["q1"] = os_.count(index=INDEX_BRUT, body=Q1)["count"]
    r["q2"] = os_.count(index=INDEX_BRUT, body=Q2)["count"]
    r["q3"] = os_.count(index=INDEX_BRUT, body=Q3)["count"]
    r["q4_brut"] = os_.count(index=INDEX_BRUT, body=Q4)["count"]
    r["q4_fr"] = os_.count(index=INDEX_FR, body=Q4)["count"]
    q5 = os_.search(index=INDEX_FR, body=Q5)
    a = q5["aggregations"]
    r["q5_total"] = q5["hits"]["total"]["value"]
    r["q5_service_tete"] = a["par_service"]["buckets"][0]["key"]
    r["q5_service_tete_n"] = a["par_service"]["buckets"][0]["doc_count"]
    r["q5_age_moyen"] = round(a["age_moyen"]["value"], 1)
    r["q5_patients"] = a["patients"]["value"]
    r["q5_par_jour"] = {b["key_as_string"][:10]: b["doc_count"] for b in a["par_jour"]["buckets"]}
    r["q6_id"] = os_.search(index=INDEX_FR, body=Q6)["hits"]["hits"][0]["_source"]["id"]
    r["requetes"] = {"Q1": Q1, "Q2": Q2, "Q3": Q3, "Q4": Q4, "Q5": Q5, "Q6": Q6}
    enregistrer("C", r)


if __name__ == "__main__":
    executer()
