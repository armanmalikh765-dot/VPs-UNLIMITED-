
#!/bin/bash
set -e

cd /app

SSH_USER="${SSH_USER:-Aryaan}"

if [ -z "$SSH_PASSWORD" ]; then
    echo "ERROR: SSH_PASSWORD Railway Variables mein set karo."
    exit 1
fi

if ! id "$SSH_USER" >/dev/null 2>&1; then
    useradd -m -s /bin/bash "$SSH_USER"
fi

echo "$SSH_USER:$SSH_PASSWORD" | chpasswd

mkdir -p /run/sshd
ssh-keygen -A

cat > /etc/ssh/sshd_config.d/railway.conf <<EOF
Port 22
ListenAddress 0.0.0.0
PasswordAuthentication yes
PermitRootLogin no
AllowUsers $SSH_USER
EOF

echo "Starting Telegram Bot..."

(
    while true; do
        cd /app
        /opt/venv/bin/python -u /app/HOST.py
        echo "Bot stopped. Restarting in 5 seconds..."
        sleep 5
    done
) &

echo "Starting SSH Server..."
exec /usr/sbin/sshd -D -e
