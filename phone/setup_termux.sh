#!/data/data/com.termux/files/usr/bin/bash
set -e
pkg update -y
pkg install -y python openssl
mkdir -p "$HOME/tanta_watcher"
cp /sdcard/Download/tanta_watcher/tanta_watcher.py "$HOME/tanta_watcher/"
cp /sdcard/Download/tanta_watcher/config.json "$HOME/tanta_watcher/"
cp /sdcard/Download/tanta_watcher/start.sh "$HOME/tanta_watcher/"
cp /sdcard/Download/tanta_watcher/stop.sh "$HOME/tanta_watcher/"
chmod 600 "$HOME/tanta_watcher/config.json"
chmod +x "$HOME/tanta_watcher/start.sh" "$HOME/tanta_watcher/stop.sh"
LINE='[ -x "$HOME/tanta_watcher/start.sh" ] && "$HOME/tanta_watcher/start.sh"'
grep -Fq "$LINE" "$HOME/.bashrc" 2>/dev/null || echo "$LINE" >> "$HOME/.bashrc"
termux-wake-lock 2>/dev/null || true
"$HOME/tanta_watcher/start.sh"
echo "TANTA_WATCHER_SETUP_OK"
