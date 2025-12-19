# 🐧 Installation sur Ubuntu/Linux

## Prérequis
- Ubuntu 20.04 ou 22.04 (recommandé)
- Accès sudo
- Connexion Internet

## Installation Rapide
```bash
# 1. Cloner le repo
git clone https://github.com/USERNAME/ddos-detection-system.git
cd ddos-detection-system

# 2. Exécuter le script d'installation
chmod +x ubuntu-install.sh
./ubuntu-install.sh
```

## Installation Manuelle

Si le script automatique ne fonctionne pas :

### Étape 1 : Installer Docker
```bash
# Mettre à jour le système
sudo apt-get update
sudo apt-get upgrade -y

# Installer Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Ajouter l'utilisateur au groupe docker
sudo usermod -aG docker $USER

# Recharger les groupes (ou déconnectez/reconnectez)
newgrp docker

# Vérifier
docker --version
```

### Étape 2 : Installer Docker Compose
```bash
# Installer Docker Compose
sudo apt-get install docker-compose-plugin -y

# Vérifier
docker compose version
```

### Étape 3 : Installer Python et Dépendances
```bash
# Installer Python 3 et pip
sudo apt-get install python3 python3-pip -y

# Installer pandas et numpy
pip3 install pandas numpy
```

### Étape 4 : Générer les Données
```bash
python3 scripts/generate_data.py
```

### Étape 5 : Lancer le Système
```bash
# Build (10-15 minutes)
docker compose build

# Démarrer
docker compose up
```

## Vérification

Dans un autre terminal :
```bash
# Test ML Service
curl http://localhost:5000/health

# Test Blockchain
curl http://localhost:5001/health
```

## Troubleshooting

### Problème : Permission denied
```bash
sudo chmod 666 /var/run/docker.sock
```

### Problème : Port déjà utilisé
```bash
# Voir quel processus utilise le port
sudo lsof -i :5000
sudo kill -9 <PID>
```