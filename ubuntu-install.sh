#!/bin/bash

echo "============================================"
echo "  DDoS Detection System - Ubuntu Setup     "
echo "============================================"
echo ""

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Fonction pour afficher les messages
success() {
    echo -e "${GREEN}✅ $1${NC}"
}

error() {
    echo -e "${RED}❌ $1${NC}"
}

warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# Vérifier si on est sur Ubuntu/Debian
if [ ! -f /etc/debian_version ]; then
    error "Ce script est conçu pour Ubuntu/Debian uniquement"
    exit 1
fi

# Demander confirmation
echo "Ce script va installer :"
echo "  - Docker"
echo "  - Docker Compose"
echo "  - Python 3 et dépendances"
echo ""
read -p "Continuer ? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    exit 1
fi

# 1. Mettre à jour le système
echo ""
echo "📦 Mise à jour du système..."
sudo apt-get update -qq
success "Système mis à jour"

# 2. Installer Docker
echo ""
echo "🐳 Installation de Docker..."
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    rm get-docker.sh
    success "Docker installé"
else
    warning "Docker déjà installé"
fi

# 3. Installer Docker Compose
echo ""
echo "🔧 Installation de Docker Compose..."
if ! docker compose version &> /dev/null; then
    sudo apt-get install docker-compose-plugin -y -qq
    success "Docker Compose installé"
else
    warning "Docker Compose déjà installé"
fi

# 4. Installer Python
echo ""
echo "🐍 Installation de Python..."
sudo apt-get install python3 python3-pip -y -qq
success "Python installé"

# 5. Installer dépendances Python
echo ""
echo "📚 Installation des dépendances Python..."
pip3 install pandas numpy -q
success "Pandas et Numpy installés"

# 6. Générer les données
echo ""
echo "📊 Génération des données d'entraînement..."
if [ ! -f dataset/preprocessed/traffic_data.csv ]; then
    python3 scripts/generate_data.py
    success "Données générées"
else
    warning "Données déjà présentes"
fi

# 7. Build Docker
echo ""
echo "🏗️  Build des containers Docker (10-15 minutes)..."
echo "☕ C'est le moment de prendre un café..."
docker compose build

if [ $? -eq 0 ]; then
    success "Build réussi"
else
    error "Échec du build"
    exit 1
fi

# Fin
echo ""
echo "============================================"
success "Installation terminée !"
echo "============================================"
echo ""
echo "Pour démarrer le système :"
echo "  docker compose up"
echo ""
echo "Pour démarrer en arrière-plan :"
echo "  docker compose up -d"
echo ""
echo "Pour voir les logs :"
echo "  docker compose logs -f"
echo ""
echo "⚠️  IMPORTANT : Si Docker ne fonctionne pas,"
echo "déconnectez-vous et reconnectez-vous pour"
echo "que les changements de groupe prennent effet."
echo ""