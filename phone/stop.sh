#!/data/data/com.termux/files/usr/bin/bash
pkill -f tanta_watcher.py 2>/dev/null || true
rm -f "$HOME/tanta_watcher/watcher.pid"
