
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    openssh-server \
    sudo \
    curl \
    wget \
    nano \
    vim \
    git \
    htop \
    net-tools \
    iproute2 \
    procps \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt /app/requirements.txt
COPY HOST.py /app/HOST.py
COPY start.sh /start.sh

RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --upgrade pip \
    && /opt/venv/bin/pip install --no-cache-dir -r /app/requirements.txt \
    && chmod +x /start.sh \
    && mkdir -p /run/sshd

EXPOSE 22

CMD ["/start.sh"]
