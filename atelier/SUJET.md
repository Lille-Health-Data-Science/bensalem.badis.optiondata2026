# Atelier évalué · De la ressource FHIR à la cohorte

M2 Data Science en santé · option Data · lancé en séance le samedi 12 décembre 2026 · **travail individuel**, noté
sur 20 · **à rendre au plus tard le samedi 16 janvier 2027 à 18 h (heure de Paris)**.

## La situation

Un hôpital fictif exporte chaque jour ses comptes rendus au format FHIR. On vous pose une question clinique :
**quels patients ont la pathologie de votre fiche de mission d'après leurs comptes rendus, et lesquels n'ont aucun
diagnostic codé ?**

Pour y répondre, vous assemblez la chaîne du module :

| Partie | Ce que vous faites | Fichier à compléter | Points | Temps conseillé |
|---|---|---|---|---|
| A · FHIR | Lire les exports, écarter ce qui doit l'être | `a_fhir.py` | 5 | 30 min |
| B · Airflow | Un DAG quotidien, rejouable, sur cinq jours | `dags/atelier_cr.py` | 6 | 45 min |
| C · OpenSearch | Un index français avec synonymes, six requêtes | `c_recherche.py` | 5,5 | 40 min |
| D · EDS-NLP | Qualifier les mentions, évaluer, construire la cohorte | `d_cohorte.py` | 3,5 | 30 min |

Les six questions rédigées de `rendu/REPONSES.md` comptent dans ces points (un peu moins de 4 points au total) : gardez un quart
d'heure pour elles.

**Votre fiche [MISSION.md](MISSION.md) fixe vos paramètres** : pathologie, horaire du DAG, nom de l'index, requêtes.
Ils diffèrent d'un étudiant à l'autre, et vos données aussi.

Toutes les données sont fictives : aucun patient réel.

## Ce qui est noté, et comment

- `rendu/reponses.json` : **écrit par vos scripts**, à chaque lancement. Ne le modifiez pas à la main.
- `rendu/controles.ndjson` : écrit par votre DAG.
- `rendu/REPONSES.md` : vos réponses rédigées.
- Votre code. Il est **rejoué sur vos données et sur un autre lot** : un chiffre recopié ou écrit en dur ne rapporte
  rien. Les codes rendus sont aussi comparés entre eux.

**Ce qui est autorisé.** Vos cours, vos TD, la documentation et les assistants IA. Le travail reste individuel :
aucun échange entre étudiants jusqu'à la date limite. Vous répondez de tout ce que vous rendez, et **toutes les réponses
rédigées sont comparées entre étudiants** : deux réponses identiques ou presque seront examinées comme une recopie.
Vos questions portent sur vos propres documents ; une réponse qui cite ceux d'une autre fiche ne rapporte rien.

Dans chaque fichier, les passages à écrire lèvent `NotImplementedError("A2 : ...")`. Le reste est fourni.

**Rendu** : dans votre dépôt de rendu, à la fin de chaque partie,

```bash
git add atelier && git commit -m "Partie A" && git push
```

Le dernier `git push` doit partir avant le **samedi 16 janvier 2027 à 18 h** (heure de Paris) : un commit plus
tardif n'est pas corrigé. Plusieurs commits valent mieux qu'un seul à la fin.

**Si une partie vous bloque**, passez à la suivante avec les fichiers de reprise (encadrés « Reprise »). Une partie
faite sur le lot de reprise est notée normalement ; seule la partie contournée est perdue.

---

## Partie A · FHIR : des exports aux comptes rendus propres (5 points)

`donnees/export/<jour>/DocumentReference.ndjson` contient les comptes rendus exportés chaque jour, du 30 novembre au
4 décembre 2026 (une ressource `DocumentReference` par ligne). `donnees/referentiel/` contient les ressources
`Patient` et `Condition`.

Le texte d'un compte rendu est dans `content[0].attachment.data`, encodé en base64 (UTF-8). Le service est dans
`context.practiceSetting.text`, le type dans `type.coding[0].code` (LOINC), le patient dans `subject.reference`.

Appliquez ces règles, **dans cet ordre**, à chaque ligne d'un export :

| Règle | Cas | Ce qu'on en fait | Compteur |
|---|---|---|---|
| R1 | La ligne n'est pas du JSON valide | rejet, motif `json` | `json` |
| R2 | `status` vaut `entered-in-error` | document annulé : ignoré, ce n'est pas un rejet | `annules` |
| R3 | Le patient n'est pas dans le référentiel | rejet, motif `patient_inconnu` | `patient_inconnu` |
| R4 | Pas de pièce jointe, ou texte vide | rejet, motif `texte_absent` | `texte_absent` |
| R5 | Même identifiant déjà vu dans le fichier | doublon : on garde la première occurrence | `doublons` |
| R6 | `relatesTo` de code `replaces` | document valide ; **celui qu'il remplace sort des comptes rendus en vigueur** | `remplacements` |

Un document remplacé peut dater d'un jour précédent. L'âge se calcule **à la date du compte rendu**, en années
révolues.

À faire dans `a_fhir.py` : A1 à A6, puis A7 (deux chiffres propres à votre fiche). `python a_fhir.py` affiche le
bilan des cinq jours et l'enregistre.

Contrôle de cohérence, pour chaque jour :
`lignes = json + annules + patient_inconnu + texte_absent + doublons + valides`.

Questions rédigées : A-1 et A-2.

> **Reprise.** Si `lire_jour` ne fonctionne pas, mettez `SOURCE = "reprise"` dans le DAG : il lira
> `reprise/jours/<jour>.json`, le résultat attendu de `lire_jour` sur le lot commun.

---

## Partie B · Airflow : un flux quotidien rejouable (6 points)

Lancez Airflow dans un second terminal : `bash airflow_lancer.sh` (interface sur le port 8080, sans mot de passe).
Après chaque modification du DAG : `bash airflow_verifier.sh` affiche les erreurs d'import.

Le DAG `atelier_cr` enchaîne quatre tâches : `extraire → valider → indexer → controler`. `extraire` et `controler`
sont fournies.

| À écrire | Attendu |
|---|---|
| B1 | Le seuil de rejets de votre fiche |
| B2 | `jour_traite` : le jour d'export traité par une exécution, selon la règle de votre fiche (heure de Paris) |
| B3 | Les réglages du DAG : horaire, fuseau, dates de début et de fin pour traiter **exactement** les cinq exports, rattrapage des exécutions passées, une seule exécution à la fois, retries, délai, alerte |
| B4 | `valider` : la porte qualité (part de rejets) et un schéma Pandera |
| B5 | `indexer` : chargement par lots dans l'index `cr_brut`, **rejouable**, qui retire les documents remplacés |
| B6 | (secours) les cinq `logical_date`, si vous devez exécuter le DAG sans l'interface |

Déroulement :

1. Activez le DAG dans l'interface : les cinq exécutions se rattrapent seules, dans l'ordre.
2. Vérifiez `rendu/controles.ndjson` : une ligne par jour, `total_index` égal à `attendu`, et égal à la colonne
   « en vigueur » de votre partie A.
3. **Rejouez** l'exécution indiquée sur votre fiche (dans l'interface : l'exécution, puis *Clear*). Une ligne
   s'ajoute au journal : le total de l'index ne doit pas avoir changé.

★ Point délicat : un document du jour rejoué a pu être remplacé depuis. Le réindexer tel quel le ferait
réapparaître. Si le contrôle échoue après le rejeu, corrigez `indexer` et repartez d'un index vide (voir « En cas de
problème ») **avant** la partie C : ses résultats dépendent du contenu de l'index.

Si l'interface ne répond pas : complétez B6 et lancez `source airflow_env.sh && python dags/atelier_cr.py`
(les cinq exécutions), puis `python dags/atelier_cr.py 2026-12-02` pour rejouer celle lancée le 2 décembre.

Questions rédigées : B-1 et B-2.

> **Reprise.** Si votre DAG ne remplit pas l'index, lancez `python reprise/charger_reprise.py` : l'index `cr_brut`
> reçoit le lot commun, et vous pouvez faire les parties C et D.

---

## Partie C · OpenSearch : chercher en français médical (5,5 points)

OpenSearch répond sur `localhost:9200`. L'index `cr_brut` (partie B) utilise l'analyseur standard.

**C1 et C2.** Créez votre index (son nom est sur votre fiche) avec deux analyseurs :

- `fr_medical`, à l'indexation : découpage `standard`, puis dans cet ordre élision, minuscules, mots vides français,
  suppression des accents (`asciifolding`), racinisation `light_french` ;
- `fr_medical_recherche`, à la recherche : le même, avec votre ligne de synonymes (`synonym_graph`) juste après les
  minuscules.

Le champ `texte` utilise `fr_medical` à l'indexation et `fr_medical_recherche` à la recherche. Les champs `id`,
`patient_id`, `service`, `type_code`, `sexe`, `remplace` et `statut` sont des mots-clés ; `date` est une date, `age`
un entier.

**C4.** Recopiez les documents de `cr_brut` dans votre index.

**C3.** Écrivez les six requêtes. « Forme longue » et « abréviation » sont celles de votre fiche.

| Requête | Index | Énoncé |
|---|---|---|
| Q1 | `cr_brut` | Les comptes rendus qui contiennent au moins un mot de la forme longue (`match`) |
| Q2 | `cr_brut` | Ceux qui contiennent la forme longue comme expression exacte |
| Q3 | `cr_brut` | Comme Q2, restreint au service et à la date de votre fiche ; le service et la date ne doivent pas modifier le score |
| Q4 | les deux | `match` sur l'abréviation : le script l'exécute sur `cr_brut`, puis sur votre index |
| Q5 | votre index | Expression exacte sur la forme longue, sans renvoyer de documents, avec quatre agrégations nommées `par_service` (par service), `age_moyen` (âge moyen), `patients` (nombre de patients distincts) et `par_jour` (par jour, fuseau de Paris) |
| Q6 | votre index | Le compte rendu le plus récent qui contient l'expression ; à date égale, le plus petit identifiant |

`python c_recherche.py` crée l'index, exécute les requêtes et enregistre les résultats.

Question rédigée : C-1.

---

## Partie D · EDS-NLP : qui a vraiment la pathologie ? (3,5 points)

Chercher un mot ne suffit pas : « Pas d'insuffisance cardiaque connue » contient le mot.

**D2.** Le pipeline : phrases, normalisation, repérage de vos formes (comparaison sur l'attribut `NORM`), négation,
antécédents familiaux, hypothèse.

**D3.** Le statut d'un compte rendu. Chaque mention est `nie` si elle est niée, sinon `familial` si elle concerne
un proche, sinon `hypothese` si elle est hypothétique, sinon `affirme`. Le compte rendu prend le premier statut
présent dans l'ordre **affirme, nie, familial, hypothese** ; `absent` s'il n'y a aucune mention.

**D4.** Écrivez le statut dans votre index (mise à jour partielle, par lots), puis comptez les comptes rendus
affirmés de votre service (clé `affirmes_service`).

**D5.** `donnees/annotations.csv` : 40 comptes rendus relus par un médecin (`oui` : le patient a la pathologie
d'après ce document). Calculez la précision et le rappel de deux méthodes : « mot-clé » (la pathologie est
mentionnée, quel que soit le statut) et « NLP » (statut `affirme`).

**D6.** La cohorte : patients ayant au moins un compte rendu affirmé ; parmi eux, ceux qui n'ont **aucune**
`Condition` confirmée (`verificationStatus` = `confirmed`) dont le code CIM-10 commence par un des préfixes de votre
fiche.

`python d_cohorte.py` exécute le tout. Si l'index vient de la reprise, mettez `SOURCE = "reprise"`.

Question rédigée : D-1.

---

## En cas de problème

| Symptôme | Solution |
|---|---|
| `ModuleNotFoundError` | `source .venv/bin/activate` (scripts) ; pour Airflow, `source airflow_env.sh` |
| `ConnectionError` vers OpenSearch | `docker compose up -d`, attendre une minute, `curl localhost:9200` |
| Le DAG n'apparaît pas dans l'interface | `bash airflow_verifier.sh` : une erreur d'import l'empêche de se charger |
| Les exécutions ne partent pas | Le DAG est en pause : l'activer. Vérifier `catchup`, `start_date` et `end_date` |
| Repartir d'un index vide | `curl -X DELETE localhost:9200/cr_brut`, supprimer `travail/` et `rendu/controles.ndjson`, puis *Clear* sur les exécutions |
| `git push` refusé | `git pull --rebase`, puis `git push` |
| Autre chose | Appeler l'enseignant |
