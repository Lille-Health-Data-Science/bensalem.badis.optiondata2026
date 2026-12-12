"""Partie C · OpenSearch : un index adapté au français médical, puis les requêtes de votre fiche de mission.

Lancer :  python c_recherche.py       (crée l'index, exécute vos requêtes, enregistre les résultats)
Si votre partie B n'a pas rempli l'index brut :  python reprise/charger_reprise.py   puis relancez ce script.
"""
from commun import INDEX_BRUT, client, enregistrer

# C1 : les paramètres de VOTRE fiche MISSION.md
INDEX_FR = "cr_irc"
NOM = "insuffisance rénale chronique"
ABREVIATION = "IRC"
SYNONYMES = ["insuffisance rénale chronique, irc, maladie rénale chronique"]
SERVICE = "Néphrologie"
DATE_SEUIL = "2026-12-01"
PHRASE = "L'insuffisance rénale chronique s'est aggravée"

# C2 : réglages et mapping de l'index (voir le sujet : analyseurs fr_medical et fr_medical_recherche)
REGLAGES = {
    "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 0,
        "analysis": {
            "filter": {
                "french_elision": {
                    "type": "elision",
                    "articles_case": True,
                    "articles": [
                        "l", "m", "t", "qu", "n", "s", "j", "d", "c", "jusqu", "quoiqu", "lorsqu", "puisqu"
                    ],
                },
                "french_stop": {
                    "type": "stop",
                    "stopwords": "_french_",
                },
                "french_stemmer": {
                    "type": "stemmer",
                    "language": "light_french",
                },
                "synonymes_irc": {
                    "type": "synonym_graph",
                    "synonyms": SYNONYMES,
                },
            },
            "analyzer": {
                "fr_medical": {
                    "tokenizer": "standard",
                    "filter": [
                        "french_elision",
                        "lowercase",
                        "french_stop",
                        "asciifolding",
                        "french_stemmer",
                    ],
                },
                "fr_medical_recherche": {
                    "tokenizer": "standard",
                    "filter": [
                        "french_elision",
                        "lowercase",
                        "synonymes_irc",
                        "french_stop",
                        "asciifolding",
                        "french_stemmer",
                    ],
                },
            },
        },
    },
    "mappings": {
        "properties": {
            "id": {"type": "keyword"},
            "patient_id": {"type": "keyword"},
            "service": {"type": "keyword"},
            "type_code": {"type": "keyword"},
            "date": {"type": "date"},
            "age": {"type": "integer"},
            "sexe": {"type": "keyword"},
            "texte": {
                "type": "text",
                "analyzer": "fr_medical",
                "search_analyzer": "fr_medical_recherche",
            },
            "remplace": {"type": "keyword"},
            "statut": {"type": "keyword"},
        }
    },
}

# C3 : les requêtes (corps JSON complets, clé "query" comprise). Voir le sujet pour l'énoncé de chacune.
Q1 = {"query": {"match": {"texte": NOM}}}

Q2 = {"query": {"match_phrase": {"texte": NOM}}}

Q3 = {
    "query": {
        "bool": {
            "must": [{"match_phrase": {"texte": NOM}}],
            "filter": [
                {"term": {"service": SERVICE}},
                {"range": {"date": {"gte": DATE_SEUIL}}},
            ],
        }
    }
}

Q4 = {"query": {"match": {"texte": ABREVIATION}}}

Q5 = {
    "size": 0,
    "query": {"match_phrase": {"texte": NOM}},
    "aggs": {
        "par_service": {"terms": {"field": "service", "size": 20}},
        "age_moyen": {"avg": {"field": "age"}},
        "patients": {"cardinality": {"field": "patient_id"}},
        "par_jour": {
            "date_histogram": {
                "field": "date",
                "calendar_interval": "day",
                "time_zone": "Europe/Paris",
            }
        },
    },
}

Q6 = {
    "size": 1,
    "query": {"match_phrase": {"texte": NOM}},
    "sort": [
        {"date": {"order": "desc"}},
        {"id": {"order": "asc"}},
    ],
}


def creer_index_fr(os_):
    """(Re)crée INDEX_FR avec vos réglages et y recopie les documents de l'index brut."""
    if os_.indices.exists(index=INDEX_FR):
        os_.indices.delete(index=INDEX_FR)
    os_.indices.create(index=INDEX_FR, body=REGLAGES)
    os_.reindex(
        body={"source": {"index": INDEX_BRUT}, "dest": {"index": INDEX_FR}},
        refresh=True,
    )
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
