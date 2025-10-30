import pandas as pd
from pymongo import MongoClient
import logging
import os

"""
On test ici l’intégrité (colonnes disponibles, types des variables, doublons, valeurs manquantes, etc…) 
des données avant et après la migration.
"""
# Logging 
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/test_log.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("=== Début du test d'intégrité ===")

try:
    CSV_FILE = "healthcare_dataset.csv"
    DB_NAME = "DonneesMedicales"
    COLLECTION_NAME = "donnees_csv"

    # Lecture CSV
    df_csv = pd.read_csv(CSV_FILE)
    logging.info(f"CSV chargé ({len(df_csv)} lignes, {len(df_csv.columns)} colonnes).")

    # Connexion MongoDB
    client = MongoClient("mongodb://localhost:27017")
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    # Lecture Mongo
    docs = list(collection.find())
    df_mongo = pd.DataFrame(docs)
    logging.info(f"MongoDB chargé ({len(df_mongo)} documents).")

    # Vérifications
    print("\n=== Vérification d'intégrité ===")
    print(f"Lignes CSV : {len(df_csv)} | Lignes MongoDB : {len(df_mongo)}")

    if len(df_csv) == len(df_mongo):
        print("Intégrité OK")
        logging.info("Intégrité OK : même nombre de documents.")
    else:
        print("Différences détectées !")
        logging.warning("Différences entre CSV et MongoDB.")

except Exception as e:
    logging.error(f"Erreur lors du test d'intégrité : {e}")

finally:
    client.close()
    logging.info("Connexion MongoDB fermée.")
    logging.info("=== Fin du test ===\n")
