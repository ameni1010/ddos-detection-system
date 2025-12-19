"""
Contrôleur SDN Ryu pour la Détection et Mitigation DDoS
"""

from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER, set_ev_cls
from ryu.ofproto import ofproto_v1_3
from ryu.lib.packet import packet, ethernet, ipv4, tcp, udp
from ryu.lib import hub
import requests
import time
import logging
from collections import defaultdict, deque

class DDoSDefenseController(app_manager.RyuApp):
    """Contrôleur SDN avec détection DDoS intégrée"""
    
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]
    
    def __init__(self, *args, **kwargs):
        super(DDoSDefenseController, self).__init__(*args, **kwargs)
        
        # Table de correspondance MAC -> Port
        self.mac_to_port = {}
        
        # Statistiques des flux (par IP source)
        self.flow_stats = defaultdict(lambda: {
            'packet_count': 0,
            'byte_count': 0,
            'start_time': time.time(),
            'last_update': time.time(),
            'history': deque(maxlen=10)
        })
        
        # IPs bloquées
        self.blocked_ips = set()
        
        # URLs des services
        self.ml_service_url = "http://ml-service:5000/predict"
        self.blockchain_url = "http://blockchain-service:5001/log"
        
        # Thread de monitoring
        self.monitor_thread = hub.spawn(self._monitor_traffic)
        
        # Datapaths (switches) connectés
        self.datapaths = {}
        
        self.logger.info("=" * 70)
        self.logger.info("🛡️  DDoS Defense Controller Initialisé")
        self.logger.info("=" * 70)
    
    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        """Gère la connexion d'un nouveau switch"""
        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        
        # Sauvegarder le datapath
        self.datapaths[datapath.id] = datapath
        
        # Installer une règle par défaut (table-miss)
        # Tous les paquets non matchés sont envoyés au contrôleur
        match = parser.OFPMatch()
        actions = [parser.OFPActionOutput(ofproto.OFPP_CONTROLLER,
                                         ofproto.OFPCML_NO_BUFFER)]
        self.add_flow(datapath, 0, match, actions)
        
        self.logger.info(f"✅ Switch connecté: {datapath.id}")
    
    def add_flow(self, datapath, priority, match, actions, idle_timeout=0, hard_timeout=0):
        """Ajoute une règle de flux sur le switch"""
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        
        # Instructions
        inst = [parser.OFPInstructionActions(ofproto.OFPIT_APPLY_ACTIONS, actions)]
        
        # Créer le FlowMod message
        mod = parser.OFPFlowMod(
            datapath=datapath,
            priority=priority,
            match=match,
            instructions=inst,
            idle_timeout=idle_timeout,
            hard_timeout=hard_timeout
        )
        
        datapath.send_msg(mod)
    
    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        """Gère les paquets entrants"""
        msg = ev.msg
        datapath = msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        in_port = msg.match['in_port']
        
        # Parser le paquet
        pkt = packet.Packet(msg.data)
        eth = pkt.get_protocols(ethernet.ethernet)[0]
        
        dst = eth.dst
        src = eth.src
        dpid = datapath.id
        
        # Apprendre l'association MAC -> Port
        self.mac_to_port.setdefault(dpid, {})
        self.mac_to_port[dpid][src] = in_port
        
        # Déterminer le port de sortie
        if dst in self.mac_to_port[dpid]:
            out_port = self.mac_to_port[dpid][dst]
        else:
            out_port = ofproto.OFPP_FLOOD
        
        actions = [parser.OFPActionOutput(out_port)]
        
        # Extraire les informations IP
        ip_pkt = pkt.get_protocol(ipv4.ipv4)
        if ip_pkt:
            src_ip = ip_pkt.src
            dst_ip = ip_pkt.dst
            
            # Vérifier si l'IP est bloquée
            if src_ip in self.blocked_ips:
                self.logger.warning(f"🚫 Paquet bloqué de: {src_ip}")
                return  # Ne pas transmettre le paquet
            
            # Mettre à jour les statistiques
            self._update_flow_stats(src_ip, len(msg.data))
        
        # Installer une règle de flux pour éviter PacketIn futur
        if out_port != ofproto.OFPP_FLOOD:
            match = parser.OFPMatch(
                in_port=in_port,
                eth_dst=dst,
                eth_src=src
            )
            
            # Vérifier si on a un buffer_id valide
            if msg.buffer_id != ofproto.OFP_NO_BUFFER:
                self.add_flow(datapath, 1, match, actions, 
                            idle_timeout=10, hard_timeout=30)
                return
            else:
                self.add_flow(datapath, 1, match, actions,
                            idle_timeout=10, hard_timeout=30)
        
        # Envoyer le paquet
        data = None
        if msg.buffer_id == ofproto.OFP_NO_BUFFER:
            data = msg.data
        
        out = parser.OFPPacketOut(
            datapath=datapath,
            buffer_id=msg.buffer_id,
            in_port=in_port,
            actions=actions,
            data=data
        )
        datapath.send_msg(out)
    
    def _update_flow_stats(self, src_ip, packet_size):
        """Met à jour les statistiques d'un flux"""
        stats = self.flow_stats[src_ip]
        current_time = time.time()
        
        stats['packet_count'] += 1
        stats['byte_count'] += packet_size
        stats['last_update'] = current_time
        
        # Calculer les taux
        duration = current_time - stats['start_time']
        if duration > 0:
            packet_rate = stats['packet_count'] / duration
            byte_rate = stats['byte_count'] / duration
        else:
            packet_rate = 0
            byte_rate = 0
        
        # Ajouter à l'historique
        snapshot = {
            'packet_count': stats['packet_count'],
            'byte_count': stats['byte_count'],
            'duration': duration,
            'packet_rate': packet_rate,
            'byte_rate': byte_rate,
            'timestamp': current_time
        }
        
        stats['history'].append(snapshot)
    
    def _monitor_traffic(self):
        """Thread de monitoring du trafic"""
        self.logger.info("🔍 Thread de monitoring démarré")
        
        while True:
            hub.sleep(10)  # Vérifier toutes les 10 secondes
            
            if not self.flow_stats:
                continue
            
            self.logger.info(f"📊 Analyse de {len(self.flow_stats)} flux...")
            
            # Analyser chaque flux
            for src_ip, stats in list(self.flow_stats.items()):
                # Ignorer les flux déjà bloqués
                if src_ip in self.blocked_ips:
                    continue
                
                # Vérifier s'il y a assez d'historique
                if len(stats['history']) < 3:
                    continue
                
                # Calculer les statistiques moyennes
                recent_history = list(stats['history'])
                
                avg_packet_rate = sum(h['packet_rate'] for h in recent_history) / len(recent_history)
                avg_byte_rate = sum(h['byte_rate'] for h in recent_history) / len(recent_history)
                
                # Détection simple par seuil
                if avg_packet_rate > 100:  # Plus de 100 pps
                    self.logger.warning(
                        f"⚠️  Trafic élevé détecté: {src_ip} "
                        f"({avg_packet_rate:.0f} pps, {avg_byte_rate:.0f} Bps)"
                    )
                    
                    # Appeler le service ML pour confirmation
                    self._check_with_ml_service(src_ip, recent_history)
    
    def _check_with_ml_service(self, src_ip, history):
        """Vérifie avec le service ML si c'est une attaque"""
        try:
            # Préparer les données pour le ML
            sequence = []
            for snapshot in history:
                sequence.append({
                    'packet_count': snapshot['packet_count'],
                    'byte_count': snapshot['byte_count'],
                    'duration': snapshot['duration'],
                    'packet_rate': snapshot['packet_rate'],
                    'byte_rate': snapshot['byte_rate']
                })
            
            # Appel au service ML
            response = requests.post(
                self.ml_service_url,
                json={'sequence': sequence},
                timeout=3
            )
            
            if response.status_code == 200:
                result = response.json()
                
                self.logger.info(
                    f"🤖 ML Prédiction pour {src_ip}: "
                    f"{result['prediction']} "
                    f"(confiance: {result['confidence']:.2%})"
                )
                
                # Si DDoS détecté avec haute confiance
                if result['prediction'] == 'DDoS' and result['confidence'] > 0.7:
                    self.logger.error(f"🚨 ATTAQUE DDoS CONFIRMÉE: {src_ip}")
                    
                    # Mitigation
                    self._mitigate_attack(src_ip, result)
                    
                    # Logging blockchain
                    self._log_to_blockchain(src_ip, result)
            
        except requests.exceptions.Timeout:
            self.logger.error("⏱️  Timeout ML service")
        except requests.exceptions.ConnectionError:
            self.logger.error("❌ ML service inaccessible")
        except Exception as e:
            self.logger.error(f"❌ Erreur ML check: {e}")
    
    def _mitigate_attack(self, src_ip, detection_result):
        """Mitigation: bloquer l'IP attaquante"""
        if src_ip in self.blocked_ips:
            return
        
        self.logger.warning(f"🔒 MITIGATION: Blocage de {src_ip}")
        
        # Ajouter à la liste des IPs bloquées
        self.blocked_ips.add(src_ip)
        
        # Installer des règles de drop sur tous les switches
        for dpid, datapath in self.datapaths.items():
            self._install_block_rule(datapath, src_ip)
        
        self.logger.info(f"✅ IP {src_ip} bloquée sur {len(self.datapaths)} switch(es)")
    
    def _install_block_rule(self, datapath, src_ip):
        """Installe une règle pour bloquer une IP"""
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        
        # Match tous les paquets de cette IP source
        match = parser.OFPMatch(eth_type=0x0800, ipv4_src=src_ip)
        
        # Actions vides = DROP
        actions = []
        
        # Priorité haute pour être sûr que ça s'applique
        self.add_flow(datapath, 100, match, actions, 
                     idle_timeout=0, hard_timeout=0)
        
        self.logger.info(f"🛡️  Règle de blocage installée pour {src_ip} sur switch {datapath.id}")
    
    def _log_to_blockchain(self, src_ip, detection_result):
        """Logger l'attaque dans la blockchain"""
        try:
            log_data = {
                'event_type': 'DDoS_DETECTED',
                'source_ip': src_ip,
                'confidence': detection_result['confidence'],
                'timestamp': time.time(),
                'action': 'BLOCKED',
                'detection_method': detection_result.get('method', 'ml')
            }
            
            response = requests.post(
                self.blockchain_url,
                json=log_data,
                timeout=3
            )
            
            if response.status_code == 200:
                self.logger.info(f"📝 Attaque loggée dans blockchain: {src_ip}")
            else:
                self.logger.error(f"❌ Échec logging blockchain: {response.status_code}")
        
        except Exception as e:
            self.logger.error(f"❌ Erreur blockchain logging: {e}")
    
    @set_ev_cls(ofp_event.EventOFPStateChange, [MAIN_DISPATCHER])
    def state_change_handler(self, ev):
        """Gère les changements d'état du switch"""
        datapath = ev.datapath
        if ev.state == MAIN_DISPATCHER:
            if datapath.id not in self.datapaths:
                self.logger.info(f"✅ Switch enregistré: {datapath.id}")
                self.datapaths[datapath.id] = datapath