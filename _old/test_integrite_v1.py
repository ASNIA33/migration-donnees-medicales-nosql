import pandas as pd
from pymongo import MongoClient

# Paramètres
CSV_FILE = "healthcare_dataset.csv"
DB_NAME = "DonneesMedicales"
COLLECTION_NAME = "donnees_csv"

# Lecture du CSV
df_csv = pd.read_csv(CSV_FILE)
print("📄 Vérification des données CSV")
print("Forme :", df_csv.shape)
print("Colonnes :", list(df_csv.columns))
print("Types de données :")
print(df_csv.dtypes)
print("\nValeurs manquantes par colonne :")
print(df_csv.isna().sum())
print(f"\nDoublons détectés : {df_csv.duplicated().sum()}")

# Connexion MongoDB
client = MongoClient("mongodb://localhost:27017")
db = client[DB_NAME]
collection = db[COLLECTION_NAME]

# Lecture depuis MongoDB
docs = list(collection.find())
df_mongo = pd.DataFrame(docs)

print("\n📦 Vérification des données importées depuis MongoDB")
print("Forme :", df_mongo.shape)
print("Colonnes :", list(df_mongo.columns))
print("\nComparaison du nombre de lignes (CSV vs MongoDB) :")
print(f"CSV : {len(df_csv)}  |  MongoDB : {len(df_mongo)}")

# Test basique d'intégrité
if len(df_csv) == len(df_mongo):
    print("\n Intégrité OK : le nombre de documents correspond.")
else:
    print("\n Alerte : différences détectées dans le nombre de lignes.")

# Fermeture
client.close()
