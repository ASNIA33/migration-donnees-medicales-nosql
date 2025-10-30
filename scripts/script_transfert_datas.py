from pymongo import MongoClient
import pandas as pd
from pathlib import Path
import logging
import os

# Racine du projet = 1 niveau au-dessus de /scripts
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
LOGS_DIR = ROOT / "logs"
CSV_FILE = DATA_DIR / "healthcare_dataset.csv"

# Logging
LOGS_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    filename=LOGS_DIR / "import_log.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("=== Début de l'import CSV → MongoDB ===")

client = None
try:
    # Connexion MongoDB dynamique
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    client = MongoClient(MONGO_URI)
    db = client["DonneesMedicales"]
    collection = db["donnees_csv"]
    logging.info(f"Connexion MongoDB OK ({MONGO_URI})")

    # Lecture CSV
    df = pd.read_csv(CSV_FILE)
    logging.info(f"CSV chargé: {CSV_FILE.name} ({len(df)} lignes, {len(df.columns)} colonnes)")
    print(df.head())

    # Insertion
    data_dict = df.to_dict("records")
    if data_dict:
        res = collection.insert_many(data_dict)
        msg = f"{len(res.inserted_ids)} documents insérés avec succès."
        print(msg)
        logging.info(msg)
    else:
        logging.warning("Aucun document à insérer (CSV vide).")

except Exception as e:
    logging.error(f"Erreur import: {e}")
    raise
finally:
    if client:
        client.close()
        logging.info("Connexion MongoDB fermée.")
    logging.info("=== Fin du processus ===")
