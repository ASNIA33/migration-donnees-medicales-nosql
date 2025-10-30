# 🏥 Migration de données CSV vers MongoDB

> Automatisation de l'import de données médicales depuis un fichier CSV vers une base de données MongoDB avec vérification d'intégrité et journalisation.

---

## 📋 Table des matières

- [Vue d'ensemble](#-vue-densemble)
- [Architecture du projet](#-architecture-du-projet)
- [Prérequis](#-prérequis)
- [Installation](#-installation)
- [Utilisation](#-utilisation)
- [Fonctionnement du script](#-fonctionnement-du-script)
- [Tests et validation](#-tests-et-validation)
- [Conteneurisation Docker](#-conteneurisation-docker)
- [Technologies utilisées](#-technologies-utilisées)
- [Aide-mémoire Docker](#-aide-mémoire-docker)
- [Licence](#-licence)
---

## 🎯 Vue d'ensemble

Ce projet permet de migrer automatiquement des données tabulaires depuis un fichier CSV (`healthcare_dataset.csv`) vers une base de données MongoDB, tout en garantissant l'intégrité et la cohérence des données transférées.

### Objectifs

- ✅ Automatiser l'import de grandes quantités de données médicales
- ✅ Valider la structure et la qualité des données
- ✅ Assurer la traçabilité via un système de logging
- ✅ Comparer les données avant et après migration
- ✅ Rendre le tout portable via Docker et Docker Compose

---

## 📁 Architecture du projet
```
projet/
├── README.md
├── config/
│   └── requirements.txt                    # Dépendances Python
├── data/
│   └── healthcare_dataset.csv              # Fichier source de données
├── logs/                                   # Dossier des logs (généré automatiquement)
│   ├── import_log.log
│   └── test_log.log
├── scripts/
│   ├── script_transfert_datas.py           # Script de transfert dats vers une base MongoDB
│   └── run.sh                              # Exécution depuis n'importe où 
└── tests/
│   ├── test_integrite.py                   # Vérification d'intégrité
│   └── test_unit.py                        # Tests unitaires (pytest)
├── Dockerfile                              # Image du conteneur Python
└── docker-compose.yml                      # Orchestration Docker
```

---

## ⚙️ Prérequis

Avant de commencer, assurez-vous d'avoir :

| Composant | Version minimale | Notes |
|-----------|------------------|-------|
| **MongoDB** | 4.0+ | Local |
| **Python** | 3.11+ | Avec pip installé |
| **Docker** | 20+ | Avec Docker Compose |
| **Environnement virtuel** | - | `venv` ou `conda` recommandé |

### Vérification MongoDB

```bash
# Vérifier que MongoDB est en cours d'exécution
mongosh --eval "db.version()"
```

---

## 📦 Installation

### 1. Cloner le projet

```bash
git clone https://github.com/ASNIA33/migration-donnees-medicales-nosql.git
cd migration-donnees-medicales-nosql
```

### 2. Créer un environnement virtuel

```bash
# Avec venv
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Ou avec conda
conda create -n migration python=3.11
conda activate migration
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

**Dépendances principales :**
- `pandas` : manipulation et lecture du CSV
- `pymongo` : connexion et opérations MongoDB
- `pytest` : tests unitaires

---

## 🚀 Utilisation(mode local)

### Étape 1 : Import du CSV vers MongoDB

```bash
python scripts/script_transfert_datas.py
```

**Résultat attendu :**
```
   Name  Age  Gender  Blood Type  Medical Condition  ...
0  John   45    Male          A+           Diabetes  ...
1  Jane   32  Female          O-           Asthma    ...
...

✓ 55500 documents insérés avec succès.
```

Le script effectue automatiquement :
- La connexion à MongoDB (`localhost:27017`)
- La lecture du fichier CSV
- L'insertion des données dans `DonneesMedicales.donnees_csv`
- La génération de logs détaillés dans `logs/import_log.log`



### Étape 2 : Vérification d'intégrité

```bash
python test/test_integrite.py
```

**Ce script vérifie :**
- Structure du CSV (colonnes, types de données)
- Valeurs manquantes et incohérences
- Détection de doublons
- Comparaison du nombre de lignes CSV vs documents MongoDB
- Cohérence des colonnes principales

**Exemple de sortie :**
```
📊 Analyse du CSV
├─ Lignes : 55000
├─ Colonnes : 15
├─ Doublons : 0
└─ Valeurs manquantes : 2

🔍 Comparaison CSV ↔ MongoDB
├─ CSV : 55000 lignes
├─ MongoDB : 55000 documents
└─ ✅ Intégrité validée
```

---

### Étape 3 : Tests unitaire

```bash
pytest -v
```

**Tests automatisés :**
- Existence de la collection dans MongoDB
- Nombre de documents = nombre de lignes CSV
- Présence des colonnes obligatoires
- Validation des types de données

---

## 🔍 Fonctionnement du script

### Architecture logique

```
                                            ┌─────────────────────┐
                                            │  healthcare.csv     │
                                            │  (Source)           │
                                            └──────────┬──────────┘
                                                       │
                                                       ▼
                                            ┌─────────────────────┐
                                            │  pandas.read_csv()  │
                                            │  Validation         │
                                            └──────────┬──────────┘
                                                       │
                                                       ▼
                                            ┌─────────────────────┐
                                            │  df.to_dict()       │
                                            │  Transformation     │
                                            └──────────┬──────────┘
                                                       │
                                                       ▼
                                            ┌─────────────────────┐
                                            │  PyMongo            │
                                            │  insert_many()      │
                                            └──────────┬──────────┘
                                                       │
                                                       ▼
                                            ┌─────────────────────┐
                                            │  MongoDB            │
                                            │  DonneesMedicales   │
                                            │  .donnees_csv       │
                                            └─────────────────────┘
```

### Détails du script `script_transfert_datas.py`

```python
# 1. Configuration du logging
# Crée automatiquement le dossier logs/ et configure les traces

# 2. Connexion MongoDB
    client = MongoClient("mongodb://localhost:27017")
    db = client["DonneesMedicales"]
    collection = db["donnees_csv"]

# 3. Lecture du CSV
    df = pd.read_csv("healthcare_dataset.csv")

# 4. Transformation
    data_dict = df.to_dict("records")

# 5. Insertion MongoDB
    collection.insert_many(data_dict)

# 6. Gestion des erreurs et fermeture
    client.close()
    
### Système de logging


```
Les logs sont enregistrés dans `logs/import_log.log` avec horodatage :
```
2025-10-30 14:23:01 - INFO - === Début de l'import CSV → MongoDB ===
2025-10-30 14:23:01 - INFO - Connexion à MongoDB réussie.
2025-10-30 14:23:02 - INFO - Fichier CSV chargé : 1000 lignes, 15 colonnes.
2025-10-30 14:23:03 - INFO - 1000 documents insérés avec succès.
2025-10-30 14:23:03 - INFO - Connexion MongoDB fermée.
```
---

## ✅ Tests et validation

### 1. Tests unitaires (pytest)

Les tests s'assurent que :

| Test | Description |
|------|-------------|
| **test_collection_exists** | La collection `donnees_csv` existe dans MongoDB |
| **test_document_count** | Nombre de documents = nombre de lignes CSV |
| **test_required_columns** | Les colonnes essentielles sont présentes |
| **test_data_types** | Les types de données sont cohérents |

### 2. Tests d'intégrité (test_integrite.py)

Effectue une analyse complète :
- Statistiques descriptives du CSV
- Détection d'anomalies (valeurs nulles, doublons)
- Comparaison structurelle CSV ↔ MongoDB
- Validation de la cohérence des données

---

## 🐳 Conteneurisation Docker

Cette partie permet d’exécuter la migration et les tests dans un environnement Docker complet.

### 📁 Architecture docker-compose
```
docker-compose
├─ Service mongodb (image officielle mongo:6.0)
│  └─ Volume persistant : mongodb_data → /data/db
│
└─ Service migration (Dockerfile Python)
   ├─ Volume ./data → /app/data
   ├─ Volume ./logs → /app/logs
   └─ Variable d’env. MONGO_URI=mongodb://mongodb:27017
```
### 📄 Fichiers Docker

#### 📄 Dockerfile

```bash
FROM python:3.11-slim
WORKDIR /app

COPY config/requirements.txt ./config/requirements.txt
RUN pip install --no-cache-dir -r config/requirements.txt

COPY . .
CMD ["bash", "scripts/run.sh"]
```

#### 📄 docker-compose.yml
```bash
version: "3.9"

services:
  mongodb:
    image: mongo:6.0
    container_name: mongodb
    restart: always
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db
    healthcheck:
      test: ["CMD", "mongo", "--quiet", "mongodb://localhost:27017/test", "--eval", "db.runCommand({ ping: 1 })"]
      interval: 5s
      timeout: 3s
      retries: 10
    networks:
      - mongo-net

  migration:
    build: .
    container_name: migration-app
    depends_on:
      mongodb:
        condition: service_healthy
    environment:
      - MONGO_URI=mongodb://mongodb:27017
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    networks:
      - mongo-net
    command: ["bash", "scripts/run.sh"]

networks:
  mongo-net:

volumes:
  mongodb_data:
```

### 🚀 Lancer l’environnement

```bash
docker-compose up --build
```

>Résultat attendu :

```bash
  Name  Age  Gender ...
✓ 55500 documents insérés avec succès.
✅ Intégrité OK
```

- Vérifier les logs

```bash
docker logs migration-app
```

- Accès MongoDB Compass

```bash
mongodb://localhost:27017
```
Idempotence (éviter les doublons)

Deux stratégies :

1️⃣ Réinitialiser la collection à chaque run
```bash
collection.drop()
```

2️⃣ Insérer uniquement si vide
```bash
if collection.estimated_document_count() == 0:
    collection.insert_many(data_dict)
```
## Nettoyage
#### Arrêter les conteneurs
```bash
docker-compose down
```
#### Tout supprimer (conteneurs + volumes)
```bash
docker-compose down -v
```
---  
## 🧭 Aide-mémoire Docker

Commandes principales

```bash
docker-compose up --build
docker ps
docker logs migration-app
docker exec -it migration-app pytest -v
docker docker exec -it mongodb mongosh
docker-compose down
docker-compose down -v

```

Variables d’environnement

```bash
environment:
  - MONGO_URI=mongodb://mongodb:27017
```

> Valeur par défaut (hors Docker) : mongodb://localhost:27017

Volumes
- `mongodb_data`→ persistance des données MongoDB
- `./data`→ CSV partagé
- `./logs`→ journaux exportés
---
## 🛠️ Technologies utilisées
```
```
| Technologie | Usage | Version |
|-------------|-------|---------|
| **Python**  | Langage principal | 3.11+ |
| **pandas**  | Manipulation de données CSV | 2.2.3 |
| **PyMongo** | Driver MongoDB pour Python | 4.15.3 |
| **MongoDB** | Base de données NoSQL | 4.0+ |
| **pytest**  | Framework de tests unitaires | 8.15.3 |
| **logging** | Traçabilité et debugging | Built-in |
| **Docker Compose** | Conteneurisation | Latest |
```
```
---

## 📝 Notes importantes

- **Duplication** : Le script n'efface pas les données existantes. Exécutez `db.donnees_csv.drop()` dans MongoDB avant de réimporter pour éviter les doublons.
- **Performance** : Pour des fichiers volumineux (>100K lignes), envisagez un import par lots avec `insert_many()` en chunks.
- **Sécurité** : En production, utilisez des variables d'environnement pour les credentials MongoDB.

---

## 📄 Licence

Ce projet rentre dans le cadre de ma formation Data Engineer chez Openclassrooms.

---

**Développé par Abd Selam M'BODJ**