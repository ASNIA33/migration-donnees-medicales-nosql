from pathlib import Path
import os
import logging
import pandas as pd
from pymongo import MongoClient

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
LOGS_DIR = ROOT / "logs"
CSV_FILE = DATA_DIR / "healthcare_dataset.csv"

LOGS_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    filename=LOGS_DIR / "test_log.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ✅ lit d'abord l’URI depuis l’environnement, par défaut localhost pour l’exécution hors Docker
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = "DonneesMedicales"
COLLECTION_NAME = "donnees_csv"


def main():
    logging.info("=== Début test d'intégrité ===")
    client = None
    try:
        df_csv = pd.read_csv(CSV_FILE)

        # ✅ utilise l’URI dynamique (en Docker: mongodb:27017)
        client = MongoClient(MONGO_URI)
        db = client[DB_NAME]
        collection = db[COLLECTION_NAME]

        docs = list(collection.find())
        df_mongo = pd.DataFrame(docs)

        print("\n=== Vérification d'intégrité ===")
        print(f"Lignes CSV : {len(df_csv)} | Lignes MongoDB : {len(df_mongo)}")

        if len(df_csv) == len(df_mongo):
            print("✅ Intégrité OK")
            logging.info("Intégrité OK : même nombre de documents.")
        else:
            print("⚠️ Différences détectées !")
            logging.warning("Différences entre CSV et MongoDB.")

    except Exception as e:
        logging.error(f"Erreur test intégrité: {e}")
        raise
    finally:
        if client:
            client.close()
            logging.info("Connexion MongoDB fermée.")
        logging.info("=== Fin test ===")


if __name__ == "__main__":
    main()