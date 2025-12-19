FROM python:3.9-slim

WORKDIR /app

# Installation de curl pour healthcheck
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Installation des dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie de l'application
COPY . .

# Création du dossier de données
RUN mkdir -p /app/data

# Exposition du port
EXPOSE 5001

# Commande de démarrage
CMD ["python", "api.py"]