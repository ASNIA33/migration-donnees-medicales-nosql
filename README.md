# 🏥 Migration de données CSV vers MongoDB

> Automatisation de l'import de données médicales depuis un fichier CSV vers une base de données MongoDB avec vérification d'intégrité, journalisation et conteneurisation complète sous Docker.

---

## 📋 Table des matières

- [Vue d'ensemble](#-vue-densemble)
- [Architecture du projet](#-architecture-du-projet)
- [Schéma des donées](#schéma-des-donées)
- [Prérequis](#️-prérequis)
- [Installation](#-installation)
- [Utilisation](#-utilisationmode-local)
- [Fonctionnement du script](#-fonctionnement-du-script)
- [Tests et validation](#étape-2--tests-et-validation)
- [Conteneurisation Docker](#-conteneurisation-docker)
- [Technologies utilisées](#️-technologies-utilisées)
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
│   └── requirements.txt            # Dépendances
├── data/
│   └── healthcare_dataset.csv
├── docker/
│   └── mongo-init.sh                # Script d’initialisation des rôles Mongo
├── logs/                            # Dossier des logs (généré automatiquement)
│   ├── import_log.log
│   └── test_log.log
├── scripts/
│   ├── script_transfert_datas.py.   # Script de transfert dats vers une base MongoDB
│   └── run.sh                       # Exécution depuis n'importe où 
├── tests/
│   ├── test_integrite.py            # Vérification d'intégrité
│   └── test_unit.py                 # Tests unitaires (pytest)
├── .env.example                     # Variables d'environnement(modèle)
├── Dockerfile                       # Image du conteneur Python
└── docker-compose.yml               # Orchestration Docker
```

---

## ⚙️ Prérequis

Avant de commencer, assurez-vous d'avoir :

| Composant | Version minimale | Notes |
|-----------|------------------|-------|
| **MongoDB** | 4.0+ | Local |
| **Python** | 3.11+ | Avec pip installé |
| **Docker** | 20+ | Avec Docker Compose |
| **Git** | 2.30+ | Gestion de version |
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

### 2. Créer un environnement virtuel (optionnel, si hors Docker)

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
pip install -r config/requirements.txt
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
=== Contrôles d'intégrité (CSV) ===
Lignes : 55500
Colonnes : 15
Doublons : 0
Valeurs manquantes : NON
✓ 55500 documents insérés avec succès.
CRUD: CRUD OK
Comparaison CSV vs MongoDB: 55500 vs 55500 (match=True)
```

→ Le script effectue automatiquement :
>- Lecture du fichier CSV via pandas
>- Vérification de l’intégrité (doublons, valeurs nulles, colonnes)
>- Connexion à MongoDB (URI configurable)
>- L'insertion des données dans la collection cible `DonneesMedicales.donnees_csv`
>- Tests CRUD automatiques pour vérifier la base
>- La génération de logs détaillés dans `logs/import_log.log`



### Étape 2 : Tests et validation
#### Tests unitaires (pytest)

```bash
python pytest -v
```

→ Ce script vérifie :
>- Existence de la collection
>- Nombre de documents cohérent
>- Détection de doublons
>- Fonction `basic_integrity_checks()` contrôles simples côté CSV (lignes, colonnes, nulls, doublons, dtypes).

#### Test d’intégrité complet

```bash
python tests/test_integrite.py
```

→ Ce script compare :
>- CSV vs MongoDB (taille, cohérence)
>- Valeurs manquantes
>- Doublons et types de données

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
### Schéma des donées
```

{
  "$jsonSchema": {
    "bsonType": "object",
    "required": [
      "_id",
      "Admission Type",
      "Age",
      "Billing Amount",
      "Blood Type",
      "Date of Admission",
      "Discharge Date",
      "Doctor",
      "Gender",
      "Hospital",
      "Insurance Provider",
      "Medical Condition",
      "Medication",
      "Name",
      "Room Number",
      "Test Results"
    ],
    "properties": {
      "_id": {
        "bsonType": "objectId"
      },
      "Admission Type": {
        "bsonType": "string"
      },
      "Age": {
        "bsonType": "int"
      },
      "Billing Amount": {
        "bsonType": "double"
      },
      "Blood Type": {
        "bsonType": "string"
      },
      "Date of Admission": {
        "bsonType": "string"
      },
      "Discharge Date": {
        "bsonType": "string"
      },
      "Doctor": {
        "bsonType": "string"
      },
      "Gender": {
        "bsonType": "string"
      },
      "Hospital": {
        "bsonType": "string"
      },
      "Insurance Provider": {
        "bsonType": "string"
      },
      "Medical Condition": {
        "bsonType": "string"
      },
      "Medication": {
        "bsonType": "string"
      },
      "Name": {
        "bsonType": "string"
      },
      "Room Number": {
        "bsonType": "int"
      },
      "Test Results": {
        "bsonType": "string"
      }
    }
  }
}

```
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

### 🚀 Lancement de l’environnement et gestion des utilisateurs et rôles MongoDB

**1- Création du fichier de configuration**

```bash
# Copier le fichier exemple
cp .env.example .env
```

**2- Configuration des variables d'environnement**
Ouvrir le fichier `.env` et modifier les mots de passe :
```bash
nano .env
# ou
code .env
```
> ⚠️ IMPORTANT : Remplacez tous les changeme_* par des mots de passe sécurisés !

**3- Lancement du projet**

```bash
docker-compose up --build
```
> `mongodb` : instance MongoDB 6.0 avec authentification

> `migration-app` : conteneur Python exécutant la migration et les tests

Attendre environ 10-15 secondes que MongoDB s'initialise complètement.

Résultat attendu :

```bash
  Name  Age  Gender ...
✓ 55500 documents insérés avec succès.
✅ Intégrité OK
...
```
**Initialisation automatique**

Lors du premier démarrage (`docker-compose up -d`), le script `docker/mongo-init.sh` :

- Crée un **utilisateur root admin** (variable `.env`)
- Crée deux utilisateurs applicatifs :
  - `app_rw` → rôle `readWrite` sur `DonneesMedicales`
  - `app_ro` → rôle `read` sur `DonneesMedicales`

**Exemple `.env`**

```bash
# Mongo Root (admin)
MONGO_INITDB_ROOT_USERNAME=admin
MONGO_INITDB_ROOT_PASSWORD=VotreMdpSecurise123!

# DB applicative
APP_DB=DonneesMedicales
APP_COLLECTION=donnees_csv

# Utilisateurs applicatifs
APP_RW_USER=app_rw
APP_RW_PWD=app_rw_pwd
APP_RO_USER=app_ro
APP_RO_PWD=app_ro_pwd

# Connexion de l'application (utilise le user readWrite)
# Hostname "mongodb" = nom de service Docker
MONGO_URI=mongodb://app_rw:app_rw_pwd@mongodb:27017/DonneesMedicales?authSource=DonneesMedicales
```

**4- Vérification des logs**

```bash
docker logs migration-app
```

### 🕵️ Vérifier les utilisateurs et rôles

Depuis l’hôte (après désactivation du Mongo local) :

```bash
#Test connexion avec admin
mongosh "mongodb://admin:adminpwd@localhost:27017/admin?authSource=admin" \
  --eval "db.adminCommand('listDatabases')"

# Liste des utilisateurs
mongosh "mongodb://admin:adminpwd@localhost:27017/admin?authSource=admin" \
  --eval "db.getSiblingDB('DonneesMedicales').getUsers()"

# Test de connexion avec app_rw
mongosh "mongodb://app_rw:app_rw_pwd@localhost:27017/DonneesMedicales?authSource=DonneesMedicales" \
  --eval "db.runCommand({ ping: 1 })"
```

**Résultat attendu :**

```bash
{ ok: 1 }
```
**Vérifiacation du port:**
```bash
lsof -i :27017

> Seul com.docker.backend doit écouter sur le port 27017 pour éviter tout conflit avec le conteneur.
```

### 🧪 Tests

**Tests automatiques**

Les tests s'exécutent automatiquement après la migration via le conteneur `migration-app`.

**Tests manuelles**
```bash
# Exécuter les tests unitaires
docker exec -it migration-app python tests/test_unit.py

# Exécuter les tests d'intégrité
docker exec -it migration-app python tests/test_integrite.py
```

## 🧭 Aide-mémoire Docker

**Commandes principales**

```bash
docker-compose up --build                 # Démarrer les services
docker ps                                 # Vérifier l'état des conteneurs
docker logs migration-app                 # Voir les logs de la migration
docker-compose restart migration.         # Relancer la migration manuellement
docker exec -it mongodb mongosh
docker exec -it migration-app pytest -v
docker-compose down                       # Arrêter les conteneurs
docker-compose down -v                    # Arrêter et supprimer les volumes (⚠️ supprime les données)
```

**Réinitialisation complète**
```bash
docker-compose down -v && docker-compose up --build
```
---
### 🚦Rappel : Volumes
```
- mongodb_data→ persistance des données MongoDB
- ./data→ CSV partagé
- ./logs→ journaux exportés
```
---
## 🛠️ Technologies utilisées
```
```
| Technologie | Usage | Version |
|-------------|-------|---------|
| **Python**  | Langage principal | 3.11+ |
| **pandas**  | Manipulation de données CSV | 2.2.3 |
| **PyMongo** | Driver MongoDB pour Python | 4.15.3 |
| **MongoDB** | Base de données NoSQL | 8.0+ |
| **pytest**  | Framework de tests unitaires | 8.15.3 |
| **logging** | Traçabilité et debugging | Built-in |
| **Docker Compose** | Orchestration | Latest |
```
```
---

## 📝 Notes importantes

- **Duplication** : Le script n'efface pas les données existantes. Exécutez `db.donnees_csv.drop()` dans MongoDB avant de réimporter pour éviter les doublons.
- **Performance** : Pour des fichiers volumineux (>100K lignes), envisagez un import par lots avec `insert_many()` en chunks.
- **Sécurité** : En production, utilisez des variables d'environnement pour les credentials MongoDB.
- Volumes : les données Mongo persistent via `mongodb_data`.

---

## 📚 Ressources

- [Documentation MongoDB](https://www.mongodb.com/docs/)
- [MongoDB Authentication](https://www.mongodb.com/docs/manual/core/authentication/)
- [Docker Compose](https://docs.docker.com/compose/)
- [PyMongo](https://pymongo.readthedocs.io/en/stable/)

---

## 📄 Licence

Ce projet rentre dans le cadre de ma formation Data Engineer chez Openclassrooms et reste libre d’utilisation à des fins éducatives.

---

**Développé par Abd Selam M'BODJ**