import pandas as pd
from pymongo import MongoClient

def test_mongo_collection_exists():
    client = MongoClient("mongodb://localhost:27017")
    db = client["DonneesMedicales"]
    assert "donnees_csv" in db.list_collection_names()
    client.close()

def test_document_count_matches():
    client = MongoClient("mongodb://localhost:27017")
    db = client["DonneesMedicales"]
    collection = db["donnees_csv"]

    df_csv = pd.read_csv("healthcare_dataset.csv")
    count_mongo = collection.count_documents({})
    assert len(df_csv) == count_mongo, "Le nombre de documents ne correspond pas."
    client.close()

def test_columns_match():
    client = MongoClient("mongodb://localhost:27017")
    db = client["DonneesMedicales"]
    collection = db["donnees_csv"]

    df_csv = pd.read_csv("healthcare_dataset.csv")
    doc = collection.find_one()
    if doc:
        mongo_cols = [k for k in doc.keys() if k != "_id"]
        assert set(df_csv.columns) == set(mongo_cols)
    client.close()