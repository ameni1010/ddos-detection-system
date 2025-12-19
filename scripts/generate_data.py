"""
Script de Génération de Données d'Entraînement
Crée un dataset synthétique pour le modèle LSTM
"""

import pandas as pd
import numpy as np
import os

def generate_sample_dataset(output_path='dataset/preprocessed/traffic_data.csv', num_samples=10000):
    """
    Génère un dataset synthétique de trafic réseau
    
    Args:
        output_path: Chemin du fichier de sortie
        num_samples: Nombre total d'échantillons à générer
    """
    
    print("=" * 70)
    print("📊 GÉNÉRATION DE DONNÉES D'ENTRAÎNEMENT")
    print("=" * 70)
    print()
    
    data = []
    
    # Générer du trafic NORMAL (50% des données)
    print(f"🟢 Génération de {num_samples//2} échantillons de trafic NORMAL...")
    
    for i in range(num_samples // 2):
        # Trafic normal : faible volume, durée normale
        duration = np.random.uniform(1, 60)  # 1-60 secondes
        packet_count = np.random.randint(10, 1000)  # 10-1000 paquets
        byte_count = packet_count * np.random.randint(64, 1500)  # Taille typique paquet
        
        packet_rate = packet_count / duration
        byte_rate = byte_count / duration
        
        data.append({
            'packet_count': packet_count,
            'byte_count': byte_count,
            'duration': duration,
            'packet_rate': packet_rate,
            'byte_rate': byte_rate,
            'label': 0  # 0 = Bénin
        })
        
        if (i + 1) % 1000 == 0:
            print(f"  ✓ {i + 1}/{num_samples//2} échantillons générés")
    
    print(f"✅ Trafic normal généré: {num_samples//2} échantillons")
    print()
    
    # Générer du trafic DDoS (50% des données)
    print(f"🔴 Génération de {num_samples//2} échantillons d'ATTAQUE DDoS...")
    
    for i in range(num_samples // 2):
        # Trafic DDoS : volume élevé, courte durée
        duration = np.random.uniform(0.1, 10)  # 0.1-10 secondes (rapide)
        packet_count = np.random.randint(1000, 10000)  # 1000-10000 paquets
        byte_count = packet_count * np.random.randint(40, 100)  # Petits paquets (SYN flood)
        
        packet_rate = packet_count / duration
        byte_rate = byte_count / duration
        
        data.append({
            'packet_count': packet_count,
            'byte_count': byte_count,
            'duration': duration,
            'packet_rate': packet_rate,
            'byte_rate': byte_rate,
            'label': 1  # 1 = DDoS
        })
        
        if (i + 1) % 1000 == 0:
            print(f"  ✓ {i + 1}/{num_samples//2} échantillons générés")
    
    print(f"✅ Trafic DDoS généré: {num_samples//2} échantillons")
    print()
    
    # Créer le DataFrame
    print("🔄 Création du DataFrame...")
    df = pd.DataFrame(data)
    
    # Mélanger les données
    print("🔀 Mélange des données...")
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Créer le dossier de sortie
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Sauvegarder en CSV
    print(f"💾 Sauvegarde dans: {output_path}")
    df.to_csv(output_path, index=False)
    
    # Statistiques
    print()
    print("=" * 70)
    print("📈 STATISTIQUES DU DATASET")
    print("=" * 70)
    print(f"Nombre total d'échantillons: {len(df)}")
    print(f"  • Échantillons normaux (label=0): {(df['label'] == 0).sum()}")
    print(f"  • Échantillons DDoS (label=1): {(df['label'] == 1).sum()}")
    print()
    
    print("📊 Statistiques par classe:")
    print("-" * 70)
    
    # Statistiques trafic normal
    normal_df = df[df['label'] == 0]
    print("\n🟢 TRAFIC NORMAL:")
    print(f"  Packet Rate  : min={normal_df['packet_rate'].min():.2f}, "
          f"max={normal_df['packet_rate'].max():.2f}, "
          f"mean={normal_df['packet_rate'].mean():.2f} pps")
    print(f"  Byte Rate    : min={normal_df['byte_rate'].min():.2f}, "
          f"max={normal_df['byte_rate'].max():.2f}, "
          f"mean={normal_df['byte_rate'].mean():.2f} Bps")
    print(f"  Packet Count : min={normal_df['packet_count'].min():.0f}, "
          f"max={normal_df['packet_count'].max():.0f}, "
          f"mean={normal_df['packet_count'].mean():.2f}")
    
    # Statistiques trafic DDoS
    ddos_df = df[df['label'] == 1]
    print("\n🔴 TRAFIC DDoS:")
    print(f"  Packet Rate  : min={ddos_df['packet_rate'].min():.2f}, "
          f"max={ddos_df['packet_rate'].max():.2f}, "
          f"mean={ddos_df['packet_rate'].mean():.2f} pps")
    print(f"  Byte Rate    : min={ddos_df['byte_rate'].min():.2f}, "
          f"max={ddos_df['byte_rate'].max():.2f}, "
          f"mean={ddos_df['byte_rate'].mean():.2f} Bps")
    print(f"  Packet Count : min={ddos_df['packet_count'].min():.0f}, "
          f"max={ddos_df['packet_count'].max():.0f}, "
          f"mean={ddos_df['packet_count'].mean():.2f}")
    
    print()
    print("=" * 70)
    print("✅ DATASET CRÉÉ AVEC SUCCÈS !")
    print("=" * 70)
    print()
    print(f"📁 Fichier: {output_path}")
    print(f"📏 Taille: {os.path.getsize(output_path) / 1024:.2f} KB")
    print()
    
    # Afficher un aperçu
    print("👀 Aperçu des premières lignes:")
    print("-" * 70)
    print(df.head(10).to_string(index=False))
    print()
    
    return df

if __name__ == '__main__':
    print()
    print("🚀 Démarrage de la génération de données...")
    print()
    
    # Générer le dataset
    df = generate_sample_dataset(
        output_path='dataset/preprocessed/traffic_data.csv',
        num_samples=10000
    )
    
    print("✅ Terminé ! Vous pouvez maintenant entraîner le modèle.")
    print()