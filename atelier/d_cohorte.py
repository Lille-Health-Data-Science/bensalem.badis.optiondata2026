"""Partie D · EDS-NLP et cohorte : qui a vraiment la pathologie, et qui n'est pas codé ?

Lancer :  python d_cohorte.py
"""
import csv

from opensearchpy import helpers

from commun import DONNEES, INDEX_BRUT, REPRISE, client, enregistrer, lire_ndjson

SOURCE = "mes_donnees"        # mettre "reprise" si l'index brut vient de reprise/charger_reprise.py
# D1 : les paramètres de VOTRE fiche MISSION.md
PATHOLOGIE = None             # le code court de votre pathologie, par exemple "ic"
FORMES = []                   # les formes à reconnaître dans le texte
PREFIXES_CIM10 = []           # les débuts de codes CIM-10, par exemple ["I50"]
INDEX_FR = None
SERVICE = None


def construire_nlp():
    """Le pipeline EDS-NLP : phrases, normalisation, repérage des formes, négation, famille, hypothèse."""
    import edsnlp
    import edsnlp.pipes as eds

    nlp = edsnlp.blank("eds")
    raise NotImplementedError("D2 : ajouter les composants du pipeline (les formes se comparent sur l'attribut NORM)")
    return nlp


def statut(nlp, texte: str) -> str:
    """« affirme », « nie », « familial », « hypothese » ou « absent » (règle de priorité : voir le sujet)."""
    raise NotImplementedError("D3 : qualifier chaque mention, puis appliquer la règle de priorité du sujet")


def executer():
    os_ = client()
    documents = [h["_source"] for h in helpers.scan(os_, index=INDEX_BRUT, query={"query": {"match_all": {}}})]
    nlp = construire_nlp()
    statuts = {d["id"]: statut(nlp, d["texte"]) for d in documents}
    r = {"documents": len(documents)}
    r["statuts"] = {s: sum(v == s for v in statuts.values()) for s in ["affirme", "nie", "familial", "hypothese", "absent"]}

    # Enrichir l'index : le statut devient un champ sur lequel on filtre
    raise NotImplementedError(
        "D4 : écrire le statut de chaque document dans INDEX_FR (mise à jour partielle par lots), puis compter dans "
        "r['affirmes_service'] les comptes rendus affirmés de votre service")

    # Évaluer contre les 40 comptes rendus relus par un médecin
    base = REPRISE if SOURCE == "reprise" else DONNEES
    nom = f"annotations_{PATHOLOGIE}.csv" if SOURCE == "reprise" else "annotations.csv"
    with open(base / nom, encoding="utf-8") as f:
        annotations = {l["id"]: l["pathologie_presente"] == "oui" for l in csv.DictReader(f, delimiter=";")}
    raise NotImplementedError(
        "D5 : précision et rappel (arrondis à 3 décimales) de deux méthodes sur les documents annotés : "
        "« mot-clé » (la pathologie est mentionnée) et « NLP » (statut affirmé) ; clés mot_cle_precision, "
        "mot_cle_rappel, nlp_precision, nlp_rappel")

    # Cohorte : patients avec au moins un compte rendu affirmé, et parmi eux ceux sans diagnostic codé
    conditions = lire_ndjson(base / "referentiel" / "Condition.ndjson")
    raise NotImplementedError(
        "D6 : patients_affirmes, patients_non_codes (aucune Condition confirmée dont le code commence par un de vos "
        "préfixes CIM-10) et taux_non_codes (3 décimales)")
    enregistrer("D", r)


if __name__ == "__main__":
    executer()
