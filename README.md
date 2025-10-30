# Migration de données CSV vers MongoDB avec PyMongo

Ce projet permet d'importer un fichier CSV dans une base de données **MongoDB** à l’aide de **Python** et de la bibliothèque **PyMongo**.
---
## Objectif
Automatiser la migration de données tabulaires (CSV) vers une base de données MongoDB tout en vérifiant l’intégrité des données avant et après l’import.

---

## Prérequis

1. **MongoDB** installé et en cours d’exécution (localement ou sur Atlas).
2. **Python 3.11+** installé.
3. Environnement virtuel activé (`conda` ou `venv`).

---

## Installation

```bash
pip install -r requirements.txt

▶️ Utilisation
1. Import du CSV vers MongoDB
python import_csv.py
Ce script :
Lit le fichier healthcare_dataset.csv.
Insère les données dans la base DonneesMedicales et la collection donnees_csv.
Affiche les 5 premières lignes du CSV pour vérification.

2. Vérification d’intégrité
python test_integrite.py
Ce script :
Vérifie la structure du CSV (colonnes, types, doublons, valeurs manquantes).
Compare les données avant et après migration.
Affiche un résumé clair dans la console.


3. Lancer les tests unitaires
pytest -v
➡️ Les tests unitaires s’assurent que :
la collection existe dans MongoDB,
le nombre de documents correspond à celui du CSV,
les colonnes principales sont cohérentes.

🧰 Technologies utilisées
- Python
- pandas
- pymongo
- pytest(pour les test unitaires)
- logging(pour les logs)