#!/bin/bash
set -e

echo "🔧 Csali Scale Installer indul..."

APP_DIR="/home/csali/webapp"
VENV_DIR="$APP_DIR/venv"
SERVICE_FILE="/etc/systemd/system/csali-scale.service"

sudo apt-get update -y
sudo apt-get install -y python3 python3-venv python3-pip git

if [ ! -d "$VENV_DIR" ]; then
  python3 -m venv "$VENV_DIR"
fi

"$VENV_DIR/bin/pip" install --upgrade pip
"$VENV_DIR/bin/pip" install -r "$APP_DIR/requirements.txt"

sudo tee "$SERVICE_FILE" > /dev/null <<EOL
[Unit]
Description=Csali Scale Webapp
After=network.target

[Service]
User=csali
WorkingDirectory=$APP_DIR
Environment=PORT=8080
ExecStart=$VENV_DIR/bin/python $APP_DIR/app.py
Restart=always

[Install]
WantedBy=multi-user.target
EOL

sudo systemctl daemon-reload
sudo systemctl enable csali-scale.service
sudo systemctl restart csali-scale.service

echo "✅ Telepítés kész! A webapp fut a 8080-as porton."
