#!/data/data/com.termux/files/usr/bin/bash
cd "$HOME/tanta_watcher" || exit 1
if [ -f watcher.pid ] && kill -0 "$(cat watcher.pid)" 2>/dev/null; then
  exit 0
fi
PY=python3
command -v "$PY" >/dev/null 2>&1 || PY=python
nohup "$PY" tanta_watcher.py >> watcher.log 2>&1 &
echo $! > watcher.pid
