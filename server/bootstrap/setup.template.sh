#!/data/data/com.termux/files/usr/bin/bash
set -e
BASE='__BASE__'
CURL=/system/bin/curl
[ -x "$CURL" ] || CURL=curl
echo "[tanta] installing packages..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -y || pkg update -y
apt-get install -y -o Dpkg::Options::="--force-confold" -o Dpkg::Options::="--force-confdef" python openssl curl || pkg install -y python openssl curl
mkdir -p "$HOME/tanta_watcher"
cd "$HOME/tanta_watcher"
for f in tanta_watcher.py config.json start.sh stop.sh; do
  echo "[tanta] fetch $f"
  "$CURL" -fsSL "$BASE/$f" -o "$f"
done
chmod 600 config.json
chmod +x start.sh stop.sh
LINE='[ -x "$HOME/tanta_watcher/start.sh" ] && "$HOME/tanta_watcher/start.sh"'
grep -Fq "$LINE" "$HOME/.bashrc" 2>/dev/null || echo "$LINE" >> "$HOME/.bashrc"
mkdir -p "$HOME/.termux/boot"
cat > "$HOME/.termux/boot/tanta.sh" <<'BOOT'
#!/data/data/com.termux/files/usr/bin/bash
termux-wake-lock 2>/dev/null || true
sleep 8
"$HOME/tanta_watcher/start.sh"
BOOT
chmod +x "$HOME/.termux/boot/tanta.sh"
termux-wake-lock 2>/dev/null || true
"$HOME/tanta_watcher/start.sh"
sleep 1
echo "[tanta] installed. watcher pid: $(cat "$HOME/tanta_watcher/watcher.pid" 2>/dev/null || echo unknown)"
echo "TANTA_WATCHER_SETUP_OK"
