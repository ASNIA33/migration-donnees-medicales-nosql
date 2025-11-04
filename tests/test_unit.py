"""
Tests unitaires simples.

Note :
- L’égalité stricte CSV vs Mongo peut échouer si vous avez lancé plusieurs migrations en mode "append".
- Pour des tests reproductibles : utilisez `MIGRATION_MODE=drop_then_insert` avant de lancer la migration.
"""

from pathlib import Path
import os
import sys

import pandas as pd
from pymongo import MongoClient

# --- accès aux fonctions du script ---
ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "scripts"
sys.path.append(str(SCRIPTS_DIR))
from script_transfert_datas import basic_integrity_checks  # noqa: E402


# --- configuration et chemins ---
CSV_FILE = ROOT / "data" / "healthcare_dataset.csv"
DB_NAME = os.getenv("APP_DB", "DonneesMedicales")
COLLECTION_NAME = os.getenv("APP_COLLECTION", "donnees_csv")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")


def test_mongo_collection_exists():
    """La collection applicative doit exister après migration."""
    client = MongoClient(MONGO_URI)
    try:
        db = client[DB_NAME]
        assert COLLECTION_NAME in db.list_collection_names()
    finally:
        client.close()


def test_document_count_matches():
    """
    Nombre de documents Mongo = nombre de lignes CSV.
    Si vous avez importé plusieurs fois en mode "append", ce test peut échouer.
       Utiliser "drop_then_insert" pour un run de test propre.
    """
    client = MongoClient(MONGO_URI)
    try:
        db = client[DB_NAME]
        collection = db[COLLECTION_NAME]

        df_csv = pd.read_csv(CSV_FILE)
        count_mongo = collection.count_documents({})
        assert len(df_csv) == count_mongo, "Le nombre de documents ne correspond pas."
    finally:
        client.close()


def test_columns_match():
    """Les colonnes du CSV doivent correspondre aux clés des documents Mongo (hors _id)."""
    client = MongoClient(MONGO_URI)
    try:
        db = client[DB_NAME]
        collection = db[COLLECTION_NAME]

        df_csv = pd.read_csv(CSV_FILE)
        doc = collection.find_one()
        assert doc is not None, "Aucun document trouvé dans la collection."
        mongo_cols = [k for k in doc.keys() if k != "_id"]
        assert set(df_csv.columns) == set(mongo_cols), "Colonnes CSV ≠ colonnes MongoDB"
    finally:
        client.close()


def test_basic_integrity_checks_function():
    """Vérifie rapidement la fonction locale de contrôle d’intégrité (sans DB)."""
    df = pd.DataFrame({"a": [1, 1, None], "b": ["x", "y", "y"]})
    checks = basic_integrity_checks(df)

    assert checks["rows"] == 3
    assert "nulls_by_col" in checks
    # doublons sur ligne entière (ici aucune ligne entièrement identique)
    assert checks["duplicates_count"] == 0


# Permet d'exécuter ce fichier directement : `python tests/test_unit.py`
if __name__ == "__main__":
    import pytest, sys
    sys.exit(pytest.main([__file__, "-v"]))
