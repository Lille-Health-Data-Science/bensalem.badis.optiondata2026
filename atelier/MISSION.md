# Fiche de mission · bensalem.badis

Cette fiche est la vôtre : les paramètres changent d'un étudiant à l'autre, et vos données aussi (lot 06).
Un code recopié chez un voisin donnera donc des réponses fausses. Le sujet commun est dans [SUJET.md](SUJET.md).

## Votre pathologie

| | |
|---|---|
| Pathologie | **insuffisance rénale chronique** (code court `irc`) |
| Abréviation | IRC |
| Formes à reconnaître dans les textes | « insuffisance rénale chronique », « IRC », « maladie rénale chronique » |
| Diagnostics codés (CIM-10) | codes commençant par N18 |

## Partie A · vos deux chiffres (A7)

- Nombre de comptes rendus en vigueur de type LOINC **11488-4** (Compte rendu de consultation).
- Âge moyen des comptes rendus en vigueur du service **Néphrologie**.

## Partie B · votre DAG

- Votre DAG tourne **tous les jours à 23 h 15** (heure de Paris) et traite **l'export du jour même** : l'exécution du 30 novembre à 23 h 15 traite l'export du 30 novembre.
- Il doit traiter exactement les cinq exports, du 30 novembre au 4 décembre 2026, puis s'arrêter.
- En cas d'échec d'une tâche : **3 nouvelles tentatives**, espacées de **20 secondes**.
- Porte qualité : le flux s'arrête si plus de **30 %** des lignes d'un export sont rejetées.
- Une fois les cinq jours passés, rejouez l'exécution qui traite l'export du **jeudi 3 décembre**.

## Partie C · votre index et vos requêtes

- Nom de votre index : `cr_irc`
- Ligne de synonymes : `insuffisance rénale chronique, irc, maladie rénale chronique`
- Requête Q3 : service **Néphrologie**, comptes rendus datés du **2026-12-01** ou après.
- Phrase à analyser : « L'insuffisance rénale chronique s'est aggravée »

## Vos questions rédigées

Elles sont dans `rendu/REPONSES.md`. Elles portent sur vos données : patient P0087, documents
CR53837 et CR23689.
