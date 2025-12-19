"""
ML Service - API de Détection DDoS
Version Simplifiée (sans modèle LSTM pour le moment)
"""

from flask import Flask, request, jsonify
import numpy as np
import logging
import os

app = Flask(__name__)

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# État du modèle (None car pas encore entraîné)
model = None
model_loaded = False

def normalize_feature(value, min_val, max_val):
    """Normalise une valeur entre 0 et 1"""
    if max_val == min_val:
        return 0
    normalized = (value - min_val) / (max_val - min_val)
    return max(0, min(1, normalized))

def simple_ddos_detection(sequence):
    """
    Détection simple basée sur des seuils
    (En attendant le vrai modèle LSTM)
    """
    if not sequence or len(sequence) == 0:
        return 0.0
    
    # Calculer les moyennes
    avg_packet_rate = sum(s.get('packet_rate', 0) for s in sequence) / len(sequence)
    avg_byte_rate = sum(s.get('byte_rate', 0) for s in sequence) / len(sequence)
    avg_packet_count = sum(s.get('packet_count', 0) for s in sequence) / len(sequence)
    
    # Détection basée sur des seuils typiques
    score = 0.0
    
    # Seuil 1 : Packet rate élevé (> 1000 pps = suspect)
    if avg_packet_rate > 1000:
        score += 0.4
    elif avg_packet_rate > 500:
        score += 0.2
    
    # Seuil 2 : Byte rate élevé (> 500KB/s = suspect)
    if avg_byte_rate > 500000:
        score += 0.3
    elif avg_byte_rate > 250000:
        score += 0.15
    
    # Seuil 3 : Nombre de paquets élevé
    if avg_packet_count > 5000:
        score += 0.3
    elif avg_packet_count > 2500:
        score += 0.15
    
    return min(score, 1.0)

@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint de vérification de santé"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model_loaded,
        'version': '1.0.0',
        'mode': 'threshold-based' if not model_loaded else 'lstm'
    }), 200

@app.route('/predict', methods=['POST'])
def predict():
    """
    Endpoint de prédiction
    
    Body attendu :
    {
        "sequence": [
            {
                "packet_count": 100,
                "byte_count": 10000,
                "duration": 1.0,
                "packet_rate": 100,
                "byte_rate": 10000
            },
            ...
        ]
    }
    """
    try:
        # Récupérer les données
        data = request.get_json()
        
        if not data or 'sequence' not in data:
            logger.warning("Requête sans 'sequence'")
            return jsonify({
                'error': 'Missing sequence data',
                'required_format': {
                    'sequence': [
                        {
                            'packet_count': 'int',
                            'byte_count': 'int',
                            'duration': 'float',
                            'packet_rate': 'float',
                            'byte_rate': 'float'
                        }
                    ]
                }
            }), 400
        
        sequence = data['sequence']
        
        if len(sequence) == 0:
            return jsonify({'error': 'Empty sequence'}), 400
        
        # Prédiction
        raw_score = simple_ddos_detection(sequence)
        
        # Classification (seuil à 0.5)
        is_ddos = raw_score > 0.5
        confidence = raw_score if is_ddos else (1 - raw_score)
        
        result = {
            'prediction': 'DDoS' if is_ddos else 'Benign',
            'confidence': float(confidence),
            'raw_score': float(raw_score),
            'threshold': 0.5,
            'method': 'threshold-based',
            'sequence_length': len(sequence)
        }
        
        # Logging
        logger.info(
            f"Prédiction: {result['prediction']} "
            f"(confiance: {confidence:.2%}, score: {raw_score:.3f})"
        )
        
        return jsonify(result), 200
        
    except KeyError as e:
        logger.error(f"Champ manquant: {e}")
        return jsonify({
            'error': f'Missing field: {str(e)}',
            'received_data': str(data)
        }), 400
        
    except Exception as e:
        logger.error(f"Erreur de prédiction: {e}", exc_info=True)
        return jsonify({
            'error': 'Prediction failed',
            'details': str(e)
        }), 500

@app.route('/batch_predict', methods=['POST'])
def batch_predict():
    """Prédiction pour plusieurs séquences"""
    try:
        data = request.get_json()
        sequences = data.get('sequences', [])
        
        if not sequences:
            return jsonify({'error': 'No sequences provided'}), 400
        
        results = []
        for seq in sequences:
            raw_score = simple_ddos_detection(seq)
            is_ddos = raw_score > 0.5
            
            results.append({
                'prediction': 'DDoS' if is_ddos else 'Benign',
                'confidence': float(raw_score if is_ddos else (1 - raw_score)),
                'raw_score': float(raw_score)
            })
        
        logger.info(f"Batch prediction: {len(results)} séquences traitées")
        
        return jsonify({
            'results': results,
            'count': len(results)
        }), 200
        
    except Exception as e:
        logger.error(f"Erreur batch prediction: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/stats', methods=['GET'])
def get_stats():
    """Statistiques du service"""
    return jsonify({
        'model_loaded': model_loaded,
        'detection_method': 'threshold-based',
        'thresholds': {
            'packet_rate': 1000,
            'byte_rate': 500000,
            'packet_count': 5000
        }
    }), 200

if __name__ == '__main__':
    logger.info("=" * 60)
    logger.info("🚀 Démarrage du ML Service")
    logger.info("=" * 60)
    logger.info(f"Mode: {'LSTM Model' if model_loaded else 'Threshold Detection'}")
    logger.info("Port: 5000")
    logger.info("=" * 60)
    
    # Démarrer le serveur Flask
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False
    )