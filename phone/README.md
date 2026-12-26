# Tanta phone watcher

One-time setup inside Andarium's Termux:

1. Push this folder to `/sdcard/Download/tanta_watcher/` (or copy files there).
2. Open Termux once and run `bash /sdcard/Download/tanta_watcher/setup_termux.sh`.
3. The watcher starts automatically; `.bashrc` also starts it whenever Termux opens.
4. Install Termux:Boot if you want it to start after Android VM boot.

The watcher finds the Tanta appapi port automatically; no fixed port.
