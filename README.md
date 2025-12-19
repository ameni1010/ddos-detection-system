# 🛡️ Système de Détection et Mitigation DDoS

## 📋 Liste des Fichiers Créés

### ✅ Racine du Projet
- [x] `docker-compose.yml` - Orchestration des services

### ✅ ML Service (4 fichiers)
- [x] `ml-service/Dockerfile`
- [x] `ml-service/requirements.txt`
- [x] `ml-service/app.py`
- [x] `ml-service/models/` (dossier vide pour le moment)

### ✅ Blockchain Service (4 fichiers)
- [x] `blockchain-service/Dockerfile`
- [x] `blockchain-service/requirements.txt`
- [x] `blockchain-service/blockchain.py`
- [x] `blockchain-service/api.py`

### ✅ Ryu Controller (3 fichiers)
- [x] `ryu-controller/Dockerfile`
- [x] `ryu-controller/requirements.txt`
- [x] `ryu-controller/controller.py`

### ✅ Mininet (2 fichiers)
- [x] `mininet/Dockerfile`
- [x] `mininet/topology.py`

### ✅ Scripts (1 fichier)
- [x] `scripts/generate_data.py`

---

## 🚀 Prochaines Étapes

Maintenant que tous les fichiers sont créés, voici ce qu'il faut faire :

### Étape 1 : Vérifier la Structure
```powershell
# Dans PowerShell, dans le dossier ddos-detection-system
tree /F
```

Vous devriez voir tous les fichiers listés ci-dessus.

### Étape 2 : Générer les Données
```powershell
python scripts\generate_data.py
```

**Résultat attendu** :
- Création du fichier `dataset/preprocessed/traffic_data.csv`
- 10,000 échantillons (5,000 normaux + 5,000 DDoS)

### Étape 3 : Build Docker
```powershell
docker-compose build
```

⏱️ **Durée** : 10-15 minutes (première fois)

### Étape 4 : Démarrer le Système
```powershell
docker-compose up
```

### Étape 5 : Tester (dans une autre fenêtre PowerShell)
```powershell
# Test ML Service
curl http://localhost:5000/health

# Test Blockchain
curl http://localhost:5001/health

# Test Prédiction
curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d "{\"sequence\":[{\"packet_count\":100,\"byte_count\":10000,\"duration\":1.0,\"packet_rate\":100,\"byte_rate\":10000}]}"
```

---

## 📊 Architecture du Système

```
┌─────────────────────────────────────────────────────────┐
│                   Docker Network                        │
│                                                         │
│  ┌──────────┐    ┌────────────┐    ┌──────────────┐  │
│  │ Mininet  │───▶│ Ryu SDN    │───▶│ ML Service   │  │
│  │ Network  │    │ Controller │    │ (Detection)  │  │
│  └──────────┘    └────────────┘    └──────────────┘  │
│       │                 │                             │
│       │                 ▼                             │
│       │         ┌────────────────┐                    │
│       └────────▶│  Blockchain    │                    │
│                 │  Logger        │                    │
│                 └────────────────┘                    │
└─────────────────────────────────────────────────────────┘
```

---

## 🎯 Fonctionnement

1. **Mininet** génère du trafic réseau (normal + attaques)
2. **Switch OpenFlow** transmet les paquets au contrôleur Ryu
3. **Ryu Controller** analyse le trafic et extrait les features
4. **ML Service** prédit si c'est une attaque DDoS
5. Si attaque détectée :
   - Ryu installe des règles pour bloquer l'IP
   - L'événement est loggé dans la **Blockchain**

---

## 🔧 Commandes Utiles

### Voir les Logs
```powershell
# Tous les services
docker-compose logs -f

# Un service spécifique
docker-compose logs -f ryu-controller
docker-compose logs -f ml-service
```

### Arrêter le Système
```powershell
# Arrêt propre
docker-compose down

# Arrêt avec suppression des volumes
docker-compose down -v
```

### Rebuild après Modifications
```powershell
# Rebuild un service
docker-compose build ml-service

# Rebuild tout
docker-compose build --no-cache
```

### Accéder à un Container
```powershell
# Bash dans ML Service
docker exec -it ml-detection bash

# Bash dans Ryu
docker exec -it ryu-sdn bash

# CLI Mininet
docker exec -it mininet-network mn
```

---

## 🐛 Dépannage

### Problème : Port déjà utilisé
```powershell
# Voir quel processus utilise le port 5000
netstat -ano | findstr :5000

# Tuer le processus
taskkill /PID <PID> /F
```

### Problème : Container ne démarre pas
```powershell
# Voir les logs d'erreur
docker-compose logs <service-name>

# Rebuild le container
docker-compose build --no-cache <service-name>
```

### Problème : "Cannot connect to Docker daemon"
- Vérifiez que **Docker Desktop** est lancé
- Redémarrez Docker Desktop

---

## 📚 Services et Ports

| Service | Port | Description |
|---------|------|-------------|
| ML Service | 5000 | API de détection ML |
| Blockchain | 5001 | API de logging |
| Ryu Controller | 6653 | OpenFlow (switch) |
| Ryu REST API | 8080 | API REST Ryu |

---

## ✅ Checklist de Vérification

Avant de lancer le système, vérifiez :

- [ ] Docker Desktop est lancé
- [ ] Tous les 14 fichiers sont créés
- [ ] Le fichier `traffic_data.csv` existe
- [ ] Les ports 5000, 5001, 6653, 8080 sont libres
- [ ] Vous êtes dans le dossier `ddos-detection-system`

---

## 🎓 Prochaines Améliorations Possibles

1. Entraîner un vrai modèle LSTM
2. Ajouter un dashboard web (Grafana)
3. Implémenter plus de types d'attaques
4. Ajouter des alertes par email
5. Intégrer avec une vraie blockchain (Ethereum)

---

**Version** : 1.0.0  
**Date** : 2024  
**Auteur** : Amani kardous