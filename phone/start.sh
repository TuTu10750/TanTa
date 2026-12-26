#!/data/data/com.termux/files/usr/bin/bash
cd "$HOME/tanta_watcher" || exit 1
if pgrep -f tanta_watcher.py >/dev/null 2>&1; then
  exit 0
fi
nohup python3 tanta_watcher.py >> watcher.log 2>&1 &
echo $! > watcher.pid
