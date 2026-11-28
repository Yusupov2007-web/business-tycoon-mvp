#!/usr/bin/env bash
# BUSINESS TYCOON MVP ni Linux serverga o'rnatish.
# Ishga tushirish: sudo bash deploy.sh
# Bu demo rejim: PostgreSQL va Redis kerak emas, SQLite + xotira ishlatiladi.

set -euo pipefail

APP_DIR="${APP_DIR:-/opt/business-tycoon}"
PORT="${PORT:-8000}"
REPO="https://github.com/Yusupov2007-web/business-tycoon-mvp.git"

if [ "$(id -u)" -ne 0 ]; then
  echo "Iltimos, sudo bash deploy.sh bilan ishga tushiring."
  exit 1
fi

for cmd in git python3 npm; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "$cmd topilmadi. Avval uni o'rnating."
    exit 1
  fi
done

if [ -d "$APP_DIR/.git" ]; then
  echo "Loyiha mavjud, yangilanadi: $APP_DIR"
  git -C "$APP_DIR" pull --ff-only
else
  echo "Loyiha yuklanadi: $APP_DIR"
  git clone "$REPO" "$APP_DIR"
fi

cd "$APP_DIR"

echo "Python muhiti tayyorlanadi..."
if ! python3 -m venv backend/.venv; then
  echo "python3-venv kerak: apt install python3-venv"
  exit 1
fi
backend/.venv/bin/pip install --upgrade pip --quiet
backend/.venv/bin/pip install -r backend/requirements.txt --quiet

echo "Frontend quriladi..."
(cd frontend && npm install --silent && npm run build)

echo "Sozlamalar yoziladi..."
cat > .env <<EOF
# Demo rejim: Telegram'siz kirish. Bot va domen tayyor bo'lgach DEV_MODE=false qiling.
DEV_MODE=true
DEBUG=false
ENVIRONMENT=development
BOT_TOKEN=
WEBAPP_URL=http://localhost:$PORT/
CORS_ORIGINS=*
DB_URL_OVERRIDE=sqlite+aiosqlite:///./tycoon.db
VITE_DEV_USER_ID=1001
TICK_SECONDS=30
EOF

echo "Systemd xizmati o'rnatiladi..."
cat > /etc/systemd/system/business-tycoon.service <<EOF
[Unit]
Description=BUSINESS TYCOON MVP
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$APP_DIR/backend
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/backend/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port $PORT
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now business-tycoon
sleep 2
systemctl status business-tycoon --no-pager || true

echo ""
echo "Tayyor!"
echo "  O'yin: http://SERVER_IP:$PORT"
echo "  API:   http://SERVER_IP:$PORT/docs"
echo "  Log:   journalctl -u business-tycoon -f"
echo "Eslatma: DEV_MODE=true — demo rejim. Haqiqiy foydalanuvchilar uchun false qiling."
