"""
API REST pour la Blockchain
"""

from flask import Flask, request, jsonify
from blockchain import Blockchain
import logging
import os
import json

app = Flask(__name__)

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialisation de la blockchain
blockchain = Blockchain(difficulty=2)

# Fichier de persistance
BLOCKCHAIN_FILE = '/app/data/blockchain.json'

def save_blockchain():
    """Sauvegarde la blockchain dans un fichier"""
    try:
        os.makedirs('/app/data', exist_ok=True)
        with open(BLOCKCHAIN_FILE, 'w') as f:
            json.dump(blockchain.get_chain(), f, indent=2)
        logger.info("✅ Blockchain sauvegardée")
    except Exception as e:
        logger.error(f"❌ Erreur sauvegarde: {e}")

def load_blockchain():
    """Charge la blockchain depuis un fichier"""
    try:
        if os.path.exists(BLOCKCHAIN_FILE):
            with open(BLOCKCHAIN_FILE, 'r') as f:
                chain_data = json.load(f)
            logger.info(f"✅ Blockchain chargée: {len(chain_data)} blocs")
    except Exception as e:
        logger.error(f"❌ Erreur chargement: {e}")

@app.route('/health', methods=['GET'])
def health_check():
    """Vérification de santé du service"""
    return jsonify({
        'status': 'healthy',
        'chain_valid': blockchain.is_chain_valid(),
        'total_blocks': len(blockchain.chain),
        'version': '1.0.0'
    }), 200

@app.route('/log', methods=['POST'])
def log_event():
    """
    Logger un événement de sécurité
    
    Body attendu:
    {
        "event_type": "DDoS_DETECTED",
        "source_ip": "10.0.0.4",
        "timestamp": 1234567890.123,
        "action": "BLOCKED",
        "confidence": 0.95
    }
    """
    try:
        data = request.get_json()
        
        # Validation des champs requis
        required_fields = ['event_type', 'source_ip', 'timestamp', 'action']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'error': f'Champ manquant: {field}',
                    'required_fields': required_fields
                }), 400
        
        # Ajouter le bloc à la blockchain
        new_block = blockchain.add_block(data)
        
        # Sauvegarder
        save_blockchain()
        
        logger.info(
            f"📝 Événement loggé: {data['event_type']} "
            f"depuis {data['source_ip']}"
        )
        
        return jsonify({
            'success': True,
            'block': new_block.to_dict(),
            'message': 'Event logged successfully'
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Erreur lors du logging: {e}")
        return jsonify({
            'error': 'Failed to log event',
            'details': str(e)
        }), 500

@app.route('/chain', methods=['GET'])
def get_chain():
    """Récupère toute la blockchain"""
    return jsonify({
        'chain': blockchain.get_chain(),
        'length': len(blockchain.chain),
        'valid': blockchain.is_chain_valid()
    }), 200

@app.route('/block/<int:index>', methods=['GET'])
def get_block(index):
    """Récupère un bloc spécifique par son index"""
    block = blockchain.get_block_by_index(index)
    
    if block:
        return jsonify(block), 200
    else:
        return jsonify({
            'error': 'Block not found',
            'index': index
        }), 404

@app.route('/search', methods=['GET'])
def search_events():
    """
    Rechercher des événements
    Query params: event_type, source_ip
    """
    event_type = request.args.get('event_type')
    source_ip = request.args.get('source_ip')
    
    results = blockchain.search_events(event_type, source_ip)
    
    return jsonify({
        'results': results,
        'count': len(results),
        'filters': {
            'event_type': event_type,
            'source_ip': source_ip
        }
    }), 200

@app.route('/stats', methods=['GET'])
def get_statistics():
    """Statistiques de la blockchain"""
    stats = blockchain.get_statistics()
    return jsonify(stats), 200

@app.route('/validate', methods=['GET'])
def validate_chain():
    """Valide l'intégrité de la blockchain"""
    is_valid = blockchain.is_chain_valid()
    
    return jsonify({
        'valid': is_valid,
        'message': 'Blockchain valide ✅' if is_valid else 'Blockchain corrompue ❌',
        'total_blocks': len(blockchain.chain)
    }), 200

@app.route('/events/recent', methods=['GET'])
def get_recent_events():
    """Récupère les événements récents"""
    limit = int(request.args.get('limit', 10))
    
    recent_blocks = blockchain.chain[-limit:]
    
    return jsonify({
        'events': [block.to_dict() for block in recent_blocks],
        'count': len(recent_blocks),
        'limit': limit
    }), 200

if __name__ == '__main__':
    logger.info("=" * 60)
    logger.info("⛓️  Démarrage du Service Blockchain")
    logger.info("=" * 60)
    
    # Charger la blockchain existante
    load_blockchain()
    
    logger.info(f"Blocs dans la chaîne: {len(blockchain.chain)}")
    logger.info(f"Chaîne valide: {blockchain.is_chain_valid()}")
    logger.info("Port: 5001")
    logger.info("=" * 60)
    
    # Démarrer le serveur
    app.run(host='0.0.0.0', port=5001, debug=False)