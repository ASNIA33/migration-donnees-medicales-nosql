
FROM python:3.11-slim

# Définition du répertoire de travail dans le conteneur
WORKDIR /app

# Copie des fichiers nécessaires
COPY config/requirements.txt ./config/requirements.txt
RUN pip install --no-cache-dir -r config/requirements.txt

# Copier tout le reste du projet
COPY . .

# Définir la commande par défaut
CMD ["bash", "scripts/run.sh"]
