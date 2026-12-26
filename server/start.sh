#!/bin/sh
cd /opt/tanta-pool || exit 1
if [ -f pool.pid ] && kill -0 "$(cat pool.pid)" 2>/dev/null; then
  exit 0
fi
mkdir -p logs /var/www/hls
nohup /usr/bin/python3 /opt/tanta-pool/pool.py >> /opt/tanta-pool/logs/server.log 2>&1 &
echo $! > pool.pid
sleep 1
cat pool.pid
