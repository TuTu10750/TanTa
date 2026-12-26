#!/data/data/com.termux/files/usr/bin/bash
set -u
BASE='__BASE__'
CURL=/system/bin/curl
[ -x "$CURL" ] || CURL=curl
cd "$HOME/tanta_watcher" 2>/dev/null || { mkdir -p "$HOME/tanta_watcher"; cd "$HOME/tanta_watcher"; }
for f in tanta_watcher.py config.json start.sh stop.sh; do
  "$CURL" -fsSL "$BASE/$f" -o "$f" || echo "fetch $f failed"
done
chmod 600 config.json
chmod +x start.sh stop.sh
PY=python3
command -v "$PY" >/dev/null 2>&1 || PY=python
if ! command -v "$PY" >/dev/null 2>&1; then
  export DEBIAN_FRONTEND=noninteractive
  apt-get -y -o Dpkg::Options::="--force-confold" -o Dpkg::Options::="--force-confdef" install python || pkg install -y python
  PY=python3
  command -v "$PY" >/dev/null 2>&1 || PY=python
fi
if [ -f watcher.pid ]; then
  kill "$(cat watcher.pid)" 2>/dev/null || true
fi
pkill -f tanta_watcher.py 2>/dev/null || true
: > watcher.log
nohup "$PY" tanta_watcher.py >> watcher.log 2>&1 &
echo $! > watcher.pid
sleep 45
LOG=$(tail -200 watcher.log 2>/dev/null | base64 | tr -d '\n')
"$CURL" -fsS -X POST "$BASE/diag" -H 'Content-Type: application/json' --data "{\"source\":\"repair\",\"python\":\"$PY\",\"log_b64\":\"$LOG\"}" >/dev/null 2>&1 || true
echo "REPAIR_DONE python=$PY"
tail -20 watcher.log 2>/dev/null
