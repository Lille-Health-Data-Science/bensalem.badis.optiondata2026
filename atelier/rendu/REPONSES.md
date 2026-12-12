# Réponses rédigées · bensalem.badis

Répondez sous chaque question, en quelques lignes. Ne modifiez pas les titres.

## A-1 · Recherche FHIR

Écrivez la requête de recherche FHIR (la ligne `GET ...`) qui renverrait, sur un serveur FHIR R4, les
DocumentReference du patient **P0087**, de type LOINC **11488-4**
(Compte rendu de consultation), datés du **2026-12-01** ou après, du plus récent au plus ancien,
par pages de 20.

Réponse :
`GET /DocumentReference?subject=Patient/P0087&type=http://loinc.org|11488-4&date=ge2026-12-01&_sort=-date&_count=20`

## A-2 · Deux documents de vos exports

Que deviennent les documents **CR53837** et **CR23689** dans votre traitement, et pourquoi ?
Citez pour chacun la règle du sujet (R1 à R6) et ce que vous avez observé dans la ressource.

Réponse :
- **CR53837** (export du `2026-12-02`, patient `P0248`) est rejeté lors du filtrage (règle **R4** : pièce jointe sans contenu inline `data` lisible) : dans `content[0].attachment`, le document référence un binaire externe via `"url": "Binary/CR53837"` au lieu d'embarquer le texte en base64 dans `data`.
- **CR23689** (export du `2026-11-30`, patient `P0194`) est d'abord retenu comme document valide, puis écarté lors du traitement de l'export du `2026-12-01` (règle **R6** : gestion des remplacements) car la ressource `CR89919` (`docStatus: "amended"`) le remplace explicitement (`relatesTo` avec `code: "replaces"` et `target: "DocumentReference/CR23689"`). Il ne figure donc pas dans la liste finale des 427 documents en vigueur.

## B-1 · Prévoir les exécutions

Votre DAG vient d'être créé, il est en pause. Vous l'activez le **jeudi 3 décembre 2026 à 10 h 00**
(heure de Paris). Quelles exécutions le scheduler lance-t-il aussitôt ? Donnez leur `logical_date` et le jour d'export
que chacune traite. Quand aura lieu l'exécution suivante ?

Réponse :
Avec `catchup=True`, une planification quotidienne à `22:15` (Europe/Paris) et `start_date` au `2026-11-30`, l'activation le **jeudi 3 décembre 2026 à 10 h 00** déclenche immédiatement le rattrapage des trois intervalles passés dont l'heure de fin (`data_interval_end`, à `22:15` le lendemain) est déjà échue :
1. `logical_date = 2026-11-30T22:15:00+01:00` → traite l'export du **30 novembre 2026** (`2026-11-30`).
2. `logical_date = 2026-12-01T22:15:00+01:00` → traite l'export du **1er décembre 2026** (`2026-12-01`).
3. `logical_date = 2026-12-02T22:15:00+01:00` → traite l'export du **2 décembre 2026** (`2026-12-02`).

L'exécution suivante (celle du **3 décembre 2026**, `logical_date = 2026-12-03T22:15:00+01:00`) aura lieu le **vendredi 4 décembre 2026 à 22 h 15** (heure de Paris), à la clôture de son intervalle de données.

## B-2 · Rejouer un jour

Vous avez rejoué l'export du **jeudi 3 décembre** après les cinq jours. Qu'est-ce qui aurait pu changer
dans l'index, et comment votre tâche `indexer` l'évite-t-elle ? Pourquoi les exécutions ne doivent-elles pas tourner
en parallèle ?

Réponse :
Rejouer le 3 décembre après le 4 décembre réindexe les documents valides du 3 décembre et réapplique ses remplacements, mais un document ajouté ou modifié le 4 décembre aurait pu être écrasé si le rejeu écrasait globalement l'index ou créait des doublons. La tâche `indexer` l'évite grâce à l'idempotence : chaque document est indexé dans OpenSearch avec son identifiant métier (`_id = doc["id"]`), ce qui met à jour le document existant sans créer de doublon, et les suppressions (`delete`) ciblent uniquement les identifiants listés dans le fichier des remplacements du jour. Les exécutions ne doivent pas tourner en parallèle (`max_active_runs=1`) afin de préserver l'ordre chronologique des jours : un remplacement du jour $J+1$ doit impérativement s'exécuter après l'indexation du jour $J$, et le fichier de contrôle cumulatif `controles.ndjson` serait exposé à des écritures concurrentes.

## C-1 · Lire les résultats

(a) Votre analyseur `fr_medical` transforme « L'insuffisance rénale chronique s'est aggravée » en une liste de termes (clé `analyse` de
`rendu/reponses.json`). Expliquez ce qui est arrivé à chaque mot, filtre par filtre.
(b) Expliquez l'écart entre `q4_brut` et `q4_fr`, puis pourquoi `q1` est plus grand que `q2`.

Réponse :
**(a)** Le tokenizer `standard` découpe d'abord la phrase en jetons (`L'insuffisance`, `rénale`, `chronique`, `s'est`, `aggravée`), puis les filtres s'appliquent successivement :
- `french_elision` supprime les élisions `L'` et `s'` → `insuffisance`, `rénale`, `chronique`, `est`, `aggravée`.
- `lowercase` passe tout en minuscules (déjà le cas après élision).
- `french_stop` conserve ces cinq jetons (`est` n'est pas filtré par la liste `_french_` par défaut de Lucene/OpenSearch, contrairement aux articles et prépositions).
- `asciifolding` retire les accents (`é` → `e`) → `insuffisance`, `renale`, `chronique`, `est`, `aggravee`.
- `french_stemmer` (`light_french`) ramène chaque mot à sa racine lexicale → `['insufisanc', 'renal', 'chron', 'est', 'agrav']`.

**(b)** Sur l'index brut (`q4_brut = 33`), `match` sur `IRC` ne retrouve que les comptes rendus contenant littéralement le sigle « IRC ». Sur `cr_irc` (`q4_fr = 241`), l'analyseur de recherche `fr_medical_recherche` active le filtre `synonymes_irc`, qui étend la requête aux formes équivalentes (« insuffisance rénale chronique » et « maladie rénale chronique »), multipliant par plus de sept le rappel. Par ailleurs, `q1` (`295`) est très supérieur à `q2` (`49`) car `match` (`Q1`, opérateur `OR` par défaut) renvoie tout document contenant au moins un des trois mots isolés (« insuffisance », « rénale » ou « chronique », par exemple *insuffisance cardiaque* ou *bronchite chronique*), alors que `match_phrase` (`Q2`) exige les trois mots consécutifs et dans l'ordre exact.

## D-1 · Regard critique

(a) Donnez l'identifiant d'un compte rendu de votre corpus que la recherche par mot-clé compte à tort, et recopiez la
phrase en cause. (b) Donnez-en un que EDS-NLP classe mal, si vous en trouvez un, et dites pourquoi.
(c) En cinq lignes : que vérifieriez-vous avant d'utiliser cette cohorte dans une étude, et quelles précautions
imposeraient des données de santé réelles ?

Réponse :
**(a)** Le compte rendu **CR42958** est compté à tort par une simple recherche par mot-clé (faux positif, précision globale de `0,538`) à cause de la phrase : *« Pas d'IRC connue. »* (ou encore **CR12640** avec *« Père aux antécédents d'IRC. »*, qui relève d'un antécédent familial).
**(b)** Sur les 40 documents annotés, le compte rendu **CR91260** est classé à tort en `affirme` par EDS-NLP alors que la vérité terrain est `non` : il contient la phrase *« Insuffisance rénale chronique à éliminer. »*, mais la locution postposée « à éliminer » n'est pas couverte par les règles par défaut du composant `eds.hypothesis` (qui détecte surtout des marqueurs placés avant le terme comme « suspicion de » ou « possible »).
**(c)** Avant d'exploiter cette cohorte (73 patients affirmés dont 28 sans code CIM-10 `N18`), il faudrait d'abord valider manuellement un échantillon de dossiers non codés pour distinguer un réel sous-codage PMSI d'un diagnostic différentiel non retenu, puis croiser avec les résultats biologiques (DFG / créatininémie) et vérifier l'exhaustivité des spécialités et des comptes rendus importés. Sur des données de santé réelles, il conviendrait de travailler dans un environnement sécurisé et cloisonné (hébergement certifié HDS, contrôle d'accès strict, journalisation des requêtes), de pseudonymiser les identifiants (IPP) et d'obtenir les autorisations réglementaires requises (conformité RGPD, méthodologie de référence CNIL / MR-004 et information des patients).
