"""
Migration CSV → MongoDB

Variables d'environnement supportées :
- MONGO_URI       : ex. "mongodb://localhost:27017" (local) ou "mongodb://mongodb:27017" (Docker)
- APP_DB          : nom de la base (defaut: DonneesMedicales)
- APP_COLLECTION  : nom de la collection (defaut: donnees_csv)
- MIGRATION_MODE  : "if_empty" | "drop_then_insert" | "append" (defaut: if_empty)
"""

from __future__ import annotations
from typing import Dict, Any, Tuple

import os
import logging
from pathlib import Path

import pandas as pd
from pymongo import MongoClient
from pymongo.collection import Collection


# Chemins projet 
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
LOGS_DIR = ROOT / "logs"
CSV_FILE = DATA_DIR / "healthcare_dataset.csv"

# Journalisation simple 
LOGS_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    filename=LOGS_DIR / "import_log.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Configuration applicative
DB_NAME = os.getenv("APP_DB", "DonneesMedicales")
COLLECTION_NAME = os.getenv("APP_COLLECTION", "donnees_csv")

# Fonctions cœur de métier
def get_mongo_client() -> MongoClient:
    """Crée un client MongoDB à partir de MONGO_URI (ou localhost par défaut)."""
    mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    client = MongoClient(mongo_uri)
    logging.info(f"Connexion MongoDB OK ({mongo_uri})")
    return client


def get_collection(client: MongoClient) -> Collection:
    """Retourne la collection applicative."""
    return client[DB_NAME][COLLECTION_NAME]


def load_csv(csv_path: Path) -> pd.DataFrame:
    """Charge le CSV et affiche un aperçu (5 premières lignes)."""
    df = pd.read_csv(csv_path)
    logging.info(f"CSV chargé: {csv_path.name} ({len(df)} lignes, {len(df.columns)} colonnes)")
    print(df.head())  # aperçu console
    return df


def basic_integrity_checks(df: pd.DataFrame) -> Dict[str, Any]:
    """Contrôles simples côté CSV (lignes, colonnes, nulls, doublons, dtypes)."""
    return {
        "rows": len(df),
        "cols": len(df.columns),
        "columns": list(df.columns),
        "nulls_by_col": df.isna().sum().to_dict(),
        "duplicates_count": int(df.duplicated().sum()),
        "dtypes": df.dtypes.astype(str).to_dict(),
    }


def print_integrity_summary(checks: Dict[str, Any]) -> None:
    """Affiche un résumé lisible des contrôles d'intégrité du CSV."""
    print("\nContrôles d'intégrité (CSV)")
    print(f"Lignes : {checks['rows']}")
    print(f"Colonnes : {checks['cols']}")
    print(f"Doublons : {checks['duplicates_count']}")
    has_nulls = any(v > 0 for v in checks["nulls_by_col"].values())
    print("Valeurs manquantes : " + ("OUI" if has_nulls else "NON"))
    if has_nulls:
        for col, n in checks["nulls_by_col"].items():
            if n > 0:
                print(f"  - {col}: {n}")
    print("Types :")
    for col, dt in checks["dtypes"].items():
        print(f"  - {col}: {dt}")


def insert_dataframe(df: pd.DataFrame, collection: Collection, mode: str = "if_empty") -> int:
    """
    Insère le DataFrame dans MongoDB.

    mode :
      - "drop_then_insert" : vide la collection puis insère (idempotent)
      - "if_empty"         : insère seulement si la collection est vide (défaut)
      - "append"           : insère systématiquement (peut créer des doublons)
    """
    if mode == "drop_then_insert":
        collection.drop()
        logging.info("Collection droppée (drop_then_insert).")

    if mode == "if_empty" and collection.estimated_document_count() > 0:
        logging.info("Collection non vide, aucune insertion (if_empty).")
        return 0

    records = df.to_dict("records")
    if not records:
        logging.warning("CSV vide, aucune insertion.")
        return 0

    result = collection.insert_many(records)
    inserted = len(result.inserted_ids)
    logging.info(f"{inserted} documents insérés (mode={mode}).")
    print(f"{inserted} documents insérés avec succès.")
    return inserted


def crud_smoketest(collection: Collection) -> Tuple[bool, str]:
    """
    Vérifie rapidement la dispo de la base via CRUD :
    - C: insert_one ; R: find_one ; U: update_one ; D: delete_one
    """
    marker = {"_marker": "healthcheck", "status": "new"}
    # C
    ins = collection.insert_one(marker)
    if not ins.inserted_id:
        return False, "CRUD: insert_one a échoué"
    # R
    doc = collection.find_one({"_marker": "healthcheck"})
    if not doc:
        return False, "CRUD: find_one n’a rien retrouvé"
    # U
    upd = collection.update_one({"_marker": "healthcheck"}, {"$set": {"status": "updated"}})
    if upd.modified_count != 1:
        return False, "CRUD: update_one n’a pas modifié"
    # D
    dele = collection.delete_one({"_marker": "healthcheck"})
    if dele.deleted_count != 1:
        return False, "CRUD: delete_one n’a pas supprimé"
    return True, "CRUD OK"


def integrity_after_insert(df_csv: pd.DataFrame, collection: Collection) -> Dict[str, Any]:
    """Compare nbr de lignes CSV vs nbr de documents MongoDB."""
    count_csv = len(df_csv)
    count_mongo = int(collection.estimated_document_count())
    report = {"csv_rows": count_csv, "mongo_docs": count_mongo, "match": count_csv == count_mongo}
    logging.info(f"Intégrité post-insert: {report}")
    return report



# Point d'entrée

def main() -> None:
    logging.info("Début de l'import CSV → MongoDB")
    client: MongoClient | None = None
    try:
        client = get_mongo_client()
        col = get_collection(client)

        df = load_csv(CSV_FILE)

        checks = basic_integrity_checks(df)
        logging.info(f"Intégrité CSV: {checks}")
        print_integrity_summary(checks)

        mode = os.getenv("MIGRATION_MODE", "if_empty")  # "drop_then_insert" | "if_empty" | "append"
        print(f"\nMode de migration : {mode}")
        insert_dataframe(df, col, mode=mode)

        ok, msg = crud_smoketest(col)
        logging.info(f"CRUD smoketest: {msg}")
        print("CRUD:", msg)

        rep = integrity_after_insert(df, col)
        print(f"Comparaison CSV vs MongoDB: {rep['csv_rows']} vs {rep['mongo_docs']} (match={rep['match']})")

    except Exception as e:
        logging.error(f"Erreur import: {e}")
        raise
    finally:
        if client:
            client.close()
            logging.info("Connexion MongoDB fermée.")
        logging.info("Fin du processus")

if __name__ == "__main__":
    main()
