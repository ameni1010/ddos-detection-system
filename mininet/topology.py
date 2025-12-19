"""
Topologie Réseau Mininet pour Simulation DDoS
"""

from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info
from mininet.link import TCLink
import time
import os
import sys

def create_topology():
    """Crée la topologie du réseau"""
    
    info("=" * 70 + "\n")
    info("🌐 Création de la Topologie Réseau Mininet\n")
    info("=" * 70 + "\n")
    
    # Créer le réseau
    net = Mininet(
        controller=RemoteController,
        switch=OVSSwitch,
        link=TCLink,
        autoSetMacs=True
    )
    
    # Récupérer l'IP du contrôleur depuis les variables d'environnement
    controller_ip = os.environ.get('CONTROLLER_IP', 'localhost')
    controller_port = int(os.environ.get('CONTROLLER_PORT', '6653'))
    
    info(f"📡 Contrôleur: {controller_ip}:{controller_port}\n")
    
    # Ajouter le contrôleur
    info("🎮 Ajout du contrôleur...\n")
    c0 = net.addController(
        'c0',
        controller=RemoteController,
        ip=controller_ip,
        port=controller_port
    )
    
    # Ajouter le switch
    info("🔀 Ajout du switch...\n")
    s1 = net.addSwitch('s1', protocols='OpenFlow13')
    
    # Ajouter les hosts
    info("💻 Ajout des hosts...\n")
    
    # Serveur (cible des attaques)
    h1 = net.addHost('h1', ip='10.0.0.1/24', mac='00:00:00:00:00:01')
    info("  ✓ h1 (Serveur): 10.0.0.1\n")
    
    # Clients normaux
    h2 = net.addHost('h2', ip='10.0.0.2/24', mac='00:00:00:00:00:02')
    info("  ✓ h2 (Client 1): 10.0.0.2\n")
    
    h3 = net.addHost('h3', ip='10.0.0.3/24', mac='00:00:00:00:00:03')
    info("  ✓ h3 (Client 2): 10.0.0.3\n")
    
    # Attaquants potentiels
    h4 = net.addHost('h4', ip='10.0.0.4/24', mac='00:00:00:00:00:04')
    info("  ✓ h4 (Attaquant 1): 10.0.0.4\n")
    
    h5 = net.addHost('h5', ip='10.0.0.5/24', mac='00:00:00:00:00:05')
    info("  ✓ h5 (Attaquant 2): 10.0.0.5\n")
    
    # Créer les liens
    info("🔗 Création des liens...\n")
    net.addLink(h1, s1, bw=100)  # 100 Mbps
    net.addLink(h2, s1, bw=10)   # 10 Mbps
    net.addLink(h3, s1, bw=10)   # 10 Mbps
    net.addLink(h4, s1, bw=100)  # 100 Mbps (attaquant)
    net.addLink(h5, s1, bw=100)  # 100 Mbps (attaquant)
    
    # Démarrer le réseau
    info("\n🚀 Démarrage du réseau...\n")
    net.start()
    
    # Attendre que le contrôleur se connecte
    info("⏳ Attente de la connexion au contrôleur...\n")
    time.sleep(5)
    
    # Test de connectivité
    info("\n🔍 Test de connectivité...\n")
    info("-" * 70 + "\n")
    result = net.pingAll()
    
    if result == 0:
        info("✅ Tous les hosts peuvent communiquer !\n")
    else:
        info(f"⚠️  {result}% de perte de paquets\n")
    
    info("-" * 70 + "\n")
    
    # Démarrer le serveur web sur h1
    info("\n🌐 Démarrage du serveur web sur h1...\n")
    h1.cmd('python3 -m http.server 80 > /dev/null 2>&1 &')
    time.sleep(2)
    
    # Générer du trafic normal
    info("📊 Génération de trafic normal...\n")
    h2.cmd('while true; do wget -q -O /dev/null http://10.0.0.1 2>/dev/null; sleep 2; done &')
    h3.cmd('while true; do wget -q -O /dev/null http://10.0.0.1 2>/dev/null; sleep 3; done &')
    
    info("\n" + "=" * 70 + "\n")
    info("✅ Réseau Mininet Prêt !\n")
    info("=" * 70 + "\n")
    info("\n📋 Commandes disponibles dans le CLI:\n")
    info("  • pingall          - Tester la connectivité\n")
    info("  • h4 ping h1       - Ping depuis h4 vers h1\n")
    info("  • h1 ifconfig      - Voir config réseau de h1\n")
    info("  • xterm h1         - Ouvrir terminal sur h1\n")
    info("\n🚨 Pour simuler une attaque DDoS:\n")
    info("  Dans le CLI, tapez:\n")
    info("  • h4 hping3 -S -p 80 --flood 10.0.0.1 &\n")
    info("  • h5 hping3 -S -p 80 --flood 10.0.0.1 &\n")
    info("\n🛑 Pour arrêter une attaque:\n")
    info("  • h4 killall hping3\n")
    info("  • h5 killall hping3\n")
    info("\n")
    
    # Entrer dans le CLI Mininet
    CLI(net)
    
    # Nettoyage
    info("\n🧹 Nettoyage...\n")
    net.stop()
    info("✅ Réseau arrêté proprement\n")

def main():
    """Fonction principale"""
    setLogLevel('info')
    
    try:
        create_topology()
    except KeyboardInterrupt:
        info("\n\n⚠️  Interruption utilisateur (Ctrl+C)\n")
        info("🧹 Nettoyage en cours...\n")
    except Exception as e:
        info(f"\n❌ Erreur: {e}\n")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup Mininet
        from mininet.clean import cleanup
        cleanup()
        info("✅ Nettoyage terminé\n")

if __name__ == '__main__':
    main()