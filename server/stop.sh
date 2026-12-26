#!/bin/sh
cd /opt/tanta-pool || exit 0
if [ -f pool.pid ]; then
  kill "$(cat pool.pid)" 2>/dev/null || true
  rm -f pool.pid
fi
pkill -f '/opt/tanta-pool/pool.py' 2>/dev/null || true
