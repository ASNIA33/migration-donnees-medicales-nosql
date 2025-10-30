import pandas as pd
from pymongo import MongoClient
import logging
import os

# Configuration du logging
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/import_log.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("=== Début de l'import CSV → MongoDB ===")

try:
    # Connexion à MongoDB
    client = MongoClient("mongodb://localhost:27017")
    db = client["DonneesMedicales"]
    collection = db["donnees_csv"]
    logging.info("Connexion à MongoDB réussie.")

    # Lecture du CSV
    df = pd.read_csv("healthcare_dataset.csv")
    logging.info(f"Fichier CSV chargé : {len(df)} lignes, {len(df.columns)} colonnes.")
    print(df.head())

    # Conversion et insertion
    data_dict = df.to_dict("records")
    if data_dict:
        result = collection.insert_many(data_dict)
        msg = f"{len(result.inserted_ids)} documents insérés avec succès."
        print(msg)
        logging.info(msg)
    else:
        logging.warning("Aucun document à insérer (fichier vide).")

except Exception as e:
    logging.error(f"Erreur lors de l'import : {e}")

finally:
    client.close()
    logging.info("Connexion MongoDB fermée.")
    logging.info("=== Fin du processus ===\n")
