#!/bin/sh
cd /opt/tanta-pool || exit 1
if ! pgrep -f '/opt/tanta-pool/pool.py' >/dev/null 2>&1; then
  nohup /usr/bin/python3 /opt/tanta-pool/pool.py >> /opt/tanta-pool/logs/server.log 2>&1 &
  sleep 1
fi
if ! pgrep -f 'cloudflared tunnel --url http://127.0.0.1:18088' >/dev/null 2>&1; then
  nohup cloudflared tunnel --url http://127.0.0.1:18088 --no-autoupdate --protocol http2 >> /opt/tanta-pool/logs/tunnel.log 2>&1 &
fi
