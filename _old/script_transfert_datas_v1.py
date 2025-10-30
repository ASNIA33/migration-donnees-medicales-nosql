# Import de pymongo
from pymongo import MongoClient
import pandas as pd

#Connexion à MongoDB local
client = MongoClient("mongodb://localhost:27017")

#Connexion à notre base de données Médicales et selection de la collection
db = client["DonneesMedicales"]
collection = db["donnees_csv"]

# Lecture du CSV avec pandas
df = pd.read_csv("healthcare_dataset.csv")

# Affichage des 5 premières lignes pour vérification
print(df.head())

# Conversion en dictionnaires (format MongoDB)
data_dict = df.to_dict("records")

# Insertion dans MongoDB
if data_dict:  # si le CSV n’est pas vide
    result = collection.insert_many(data_dict)
    print(f"{len(result.inserted_ids)} documents insérés avec succès.")
else:
    print("Aucun document à insérer (fichier vide).")

#Fermeture de la connexion
client.close()