"""Partie D · EDS-NLP et cohorte : qui a vraiment la pathologie, et qui n'est pas codé ?

Lancer :  python d_cohorte.py
"""
import csv

from opensearchpy import helpers

from commun import DONNEES, INDEX_BRUT, REPRISE, client, enregistrer, lire_ndjson

SOURCE = "mes_donnees"        # mettre "reprise" si l'index brut vient de reprise/charger_reprise.py
# D1 : les paramètres de VOTRE fiche MISSION.md
PATHOLOGIE = "irc"
FORMES = ["insuffisance rénale chronique", "IRC", "maladie rénale chronique"]
PREFIXES_CIM10 = ["N18"]
INDEX_FR = "cr_irc"
SERVICE = "Néphrologie"


def construire_nlp():
    """Le pipeline EDS-NLP : phrases, normalisation, repérage des formes, négation, famille, hypothèse."""
    import edsnlp
    import edsnlp.pipes as eds

    nlp = edsnlp.blank("eds")
    nlp.add_pipe(eds.sentences())
    nlp.add_pipe(eds.normalizer())
    nlp.add_pipe(eds.matcher(terms={PATHOLOGIE: FORMES}, attr="NORM"))
    nlp.add_pipe(eds.negation())
    nlp.add_pipe(eds.family())
    nlp.add_pipe(eds.hypothesis())
    return nlp


def statut(nlp, texte: str) -> str:
    """« affirme », « nie », « familial », « hypothese » ou « absent » (règle de priorité : voir le sujet)."""
    doc = nlp(texte)
    if not doc.ents:
        return "absent"

    etats = set()
    for ent in doc.ents:
        if ent._.negation:
            etats.add("nie")
        elif ent._.family:
            etats.add("familial")
        elif ent._.hypothesis:
            etats.add("hypothese")
        else:
            etats.add("affirme")

    for prioritaire in ["affirme", "nie", "familial", "hypothese"]:
        if prioritaire in etats:
            return prioritaire
    return "absent"


def metriques(predictions: dict, verite: dict) -> tuple[float, float]:
    vp = sum(1 for doc_id, vrai in verite.items() if vrai and predictions.get(doc_id, False))
    fp = sum(1 for doc_id, vrai in verite.items() if not vrai and predictions.get(doc_id, False))
    fn = sum(1 for doc_id, vrai in verite.items() if vrai and not predictions.get(doc_id, False))
    precision = round(vp / (vp + fp), 3) if (vp + fp) > 0 else 0.0
    rappel = round(vp / (vp + fn), 3) if (vp + fn) > 0 else 0.0
    return precision, rappel


def executer():
    os_ = client()
    documents = [h["_source"] for h in helpers.scan(os_, index=INDEX_BRUT, query={"query": {"match_all": {}}})]
    nlp = construire_nlp()
    statuts = {d["id"]: statut(nlp, d["texte"]) for d in documents}
    r = {"documents": len(documents)}
    r["statuts"] = {s: sum(v == s for v in statuts.values()) for s in ["affirme", "nie", "familial", "hypothese", "absent"]}

    # Enrichir l'index : le statut devient un champ sur lequel on filtre
    actions = [
        {
            "_op_type": "update",
            "_index": INDEX_FR,
            "_id": doc_id,
            "doc": {"statut": st},
        }
        for doc_id, st in statuts.items()
    ]
    helpers.bulk(os_, actions, refresh="wait_for")
    requete_service = {
        "query": {
            "bool": {
                "filter": [
                    {"term": {"statut": "affirme"}},
                    {"term": {"service": SERVICE}},
                ]
            }
        }
    }
    r["affirmes_service"] = os_.count(index=INDEX_FR, body=requete_service)["count"]

    # Évaluer contre les 40 comptes rendus relus par un médecin
    base = REPRISE if SOURCE == "reprise" else DONNEES
    nom = f"annotations_{PATHOLOGIE}.csv" if SOURCE == "reprise" else "annotations.csv"
    with open(base / nom, encoding="utf-8") as f:
        annotations = {l["id"]: l["pathologie_presente"] == "oui" for l in csv.DictReader(f, delimiter=";")}

    pred_mot_cle = {doc_id: statuts[doc_id] != "absent" for doc_id in annotations}
    pred_nlp = {doc_id: statuts[doc_id] == "affirme" for doc_id in annotations}
    r["mot_cle_precision"], r["mot_cle_rappel"] = metriques(pred_mot_cle, annotations)
    r["nlp_precision"], r["nlp_rappel"] = metriques(pred_nlp, annotations)

    # Cohorte : patients avec au moins un compte rendu affirmé, et parmi eux ceux sans diagnostic codé
    conditions = lire_ndjson(base / "referentiel" / "Condition.ndjson")
    patients_codes = set()
    for cond in conditions:
        verif = (cond.get("verificationStatus") or {}).get("coding", [])
        est_confirme = any(c.get("code") == "confirmed" for c in verif)
        if not est_confirme:
            continue
        codings = (cond.get("code") or {}).get("coding", [])
        a_prefixe = any(
            any((c.get("code") or "").startswith(pref) for pref in PREFIXES_CIM10)
            for c in codings
        )
        if a_prefixe:
            ref = (cond.get("subject") or {}).get("reference", "")
            if "/" in ref:
                patients_codes.add(ref.split("/")[-1])

    patients_affirmes = {d["patient_id"] for d in documents if statuts[d["id"]] == "affirme"}
    patients_non_codes = patients_affirmes - patients_codes

    r["patients_affirmes"] = len(patients_affirmes)
    r["patients_non_codes"] = len(patients_non_codes)
    r["taux_non_codes"] = round(len(patients_non_codes) / len(patients_affirmes), 3) if patients_affirmes else 0.0
    enregistrer("D", r)


if __name__ == "__main__":
    executer()
