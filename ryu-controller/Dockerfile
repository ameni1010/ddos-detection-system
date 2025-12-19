FROM python:3.9-slim

WORKDIR /app

# Dépendances système
RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    libssl-dev \
    libffi-dev \
 && rm -rf /var/lib/apt/lists/*

# 🔥 Fix Ryu: versions compatibles pip + setuptools
RUN pip install "pip<23.0" \
 && pip install "setuptools<58.0.0" wheel

# Copier requirements
COPY requirements.txt .

# 🔑 Installation Ryu sans PEP517
RUN pip install --no-cache-dir --no-build-isolation -r requirements.txt

# Copier le code
COPY . .

EXPOSE 6653 8080

CMD ["ryu-manager", "controller.py", "--verbose"]
