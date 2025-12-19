FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive

# Installation de Mininet et dépendances
RUN apt-get update && apt-get install -y \
    mininet \
    openvswitch-switch \
    openvswitch-testcontroller \
    python3 \
    python3-pip \
    hping3 \
    wget \
    net-tools \
    iputils-ping \
    iproute2 \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copie des fichiers
COPY topology.py .

# Script de démarrage d'OVS
RUN echo '#!/bin/bash\n\
service openvswitch-switch start\n\
python3 /app/topology.py\n\
' > /app/start.sh && chmod +x /app/start.sh

CMD ["/bin/bash", "/app/start.sh"]