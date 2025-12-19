"""
Blockchain Simple pour Logging Sécurisé
"""

import hashlib
import json
import time
from typing import List, Dict, Any

class Block:
    """Représente un bloc dans la blockchain"""
    
    def __init__(self, index: int, timestamp: float, data: Dict[Any, Any], 
                 previous_hash: str, nonce: int = 0):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.calculate_hash()
    
    def calculate_hash(self) -> str:
        """Calcule le hash SHA-256 du bloc"""
        block_content = {
            'index': self.index,
            'timestamp': self.timestamp,
            'data': self.data,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce
        }
        
        block_string = json.dumps(block_content, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def mine_block(self, difficulty: int = 2):
        """
        Proof of Work - Mine le bloc
        difficulty=2 signifie que le hash doit commencer par '00'
        """
        target = '0' * difficulty
        
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        
        return self.hash
    
    def to_dict(self) -> Dict:
        """Convertit le bloc en dictionnaire"""
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'data': self.data,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce,
            'hash': self.hash
        }


class Blockchain:
    """Blockchain pour logger les événements de sécurité"""
    
    def __init__(self, difficulty: int = 2):
        self.chain: List[Block] = []
        self.difficulty = difficulty
        self.create_genesis_block()
    
    def create_genesis_block(self):
        """Crée le premier bloc (Genesis Block)"""
        genesis_data = {
            'event_type': 'GENESIS',
            'message': 'DDoS Detection System - Genesis Block',
            'version': '1.0.0'
        }
        
        genesis_block = Block(
            index=0,
            timestamp=time.time(),
            data=genesis_data,
            previous_hash='0'
        )
        
        genesis_block.mine_block(self.difficulty)
        self.chain.append(genesis_block)
    
    def get_latest_block(self) -> Block:
        """Retourne le dernier bloc de la chaîne"""
        return self.chain[-1]
    
    def add_block(self, data: Dict[Any, Any]) -> Block:
        """Ajoute un nouveau bloc à la chaîne"""
        latest_block = self.get_latest_block()
        
        new_block = Block(
            index=latest_block.index + 1,
            timestamp=time.time(),
            data=data,
            previous_hash=latest_block.hash
        )
        
        # Mine le bloc (Proof of Work)
        new_block.mine_block(self.difficulty)
        
        # Ajoute à la chaîne
        self.chain.append(new_block)
        
        return new_block
    
    def is_chain_valid(self) -> bool:
        """Vérifie l'intégrité de la blockchain"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            # Vérifier que le hash du bloc est correct
            if current_block.hash != current_block.calculate_hash():
                return False
            
            # Vérifier que le previous_hash correspond
            if current_block.previous_hash != previous_block.hash:
                return False
        
        return True
    
    def get_chain(self) -> List[Dict]:
        """Retourne toute la chaîne sous forme de liste"""
        return [block.to_dict() for block in self.chain]
    
    def get_block_by_index(self, index: int) -> Dict:
        """Récupère un bloc par son index"""
        if 0 <= index < len(self.chain):
            return self.chain[index].to_dict()
        return None
    
    def search_events(self, event_type: str = None, source_ip: str = None) -> List[Dict]:
        """Recherche des événements spécifiques"""
        results = []
        
        for block in self.chain[1:]:  # Skip genesis
            data = block.data
            
            match = True
            
            if event_type and data.get('event_type') != event_type:
                match = False
            
            if source_ip and data.get('source_ip') != source_ip:
                match = False
            
            if match:
                results.append(block.to_dict())
        
        return results
    
    def get_statistics(self) -> Dict:
        """Statistiques de la blockchain"""
        total_blocks = len(self.chain)
        
        # Compter les événements par type
        event_counts = {}
        for block in self.chain[1:]:
            event_type = block.data.get('event_type', 'UNKNOWN')
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
        
        return {
            'total_blocks': total_blocks,
            'event_counts': event_counts,
            'chain_valid': self.is_chain_valid(),
            'latest_block': self.get_latest_block().to_dict() if self.chain else None
        }