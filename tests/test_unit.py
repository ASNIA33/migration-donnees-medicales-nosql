from pathlib import Path
import pandas as pd
from pymongo import MongoClient

# === Chemins robustes ===
ROOT = Path(__file__).resolve().parents[1]
CSV_FILE = ROOT / "data" / "healthcare_dataset.csv"

DB_NAME = "DonneesMedicales"
COLLECTION_NAME = "donnees_csv"
MONGO_URI = "mongodb://localhost:27017"


def test_mongo_collection_exists():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    assert COLLECTION_NAME in db.list_collection_names()
    client.close()


def test_document_count_matches():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    df_csv = pd.read_csv(CSV_FILE)
    count_mongo = collection.count_documents({})
    assert len(df_csv) == count_mongo, "Le nombre de documents ne correspond pas."
    client.close()


def test_columns_match():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    df_csv = pd.read_csv(CSV_FILE)
    doc = collection.find_one()
    assert doc is not None, "Aucun document trouvé dans la collection."
    mongo_cols = [k for k in doc.keys() if k != "_id"]
    assert set(df_csv.columns) == set(mongo_cols), "Colonnes CSV ≠ colonnes MongoDB"
    client.close()