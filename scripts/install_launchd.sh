#!/bin/bash
# Make BRINA always-on (Dec 1, 2026): launchd starts the
# server + the morning watcher at login and restarts them
# if they ever die. Run once:
#   ROKU_IP=<your roku ip> bash scripts/install_launchd.sh
# (ROKU_IP is baked into the watcher agent only if given.)
set -e
DIR="$(cd "$(dirname "$0")/.." && pwd)"
LA="$HOME/Library/LaunchAgents"; mkdir -p "$LA"
if [ ! -f "$DIR/scripts/run_server_local.sh" ]; then
  echo "First: cp scripts/run_server_local.sh.example scripts/run_server_local.sh"
  echo "Fill in the values, then: chmod +x scripts/run_server_local.sh"
  exit 1
fi
cat > "$LA/com.brina.server.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.brina.server</string>
  <key>ProgramArguments</key><array><string>/bin/bash</string><string>$DIR/scripts/run_server_local.sh</string></array>
  <key>WorkingDirectory</key><string>$DIR</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$DIR/logs-server.log</string>
  <key>StandardErrorPath</key><string>$DIR/logs-server.log</string>
</dict></plist>
PLIST
ROKU_IP="${ROKU_IP:-$(grep -oE \"ROKU_IP='[0-9.]+'\" "$DIR/scripts/run_server_local.sh" | grep -oE '[0-9.]+' | head -1)}"
ENVBLK=""
if [ -n "$ROKU_IP" ]; then
  ENVBLK="<key>EnvironmentVariables</key><dict><key>ROKU_IP</key><string>$ROKU_IP</string></dict>"
fi
cat > "$LA/com.brina.morningwake.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.brina.morningwake</string>
  <key>ProgramArguments</key><array><string>$DIR/.venv/bin/python</string><string>$DIR/scripts/morning_wake.py</string></array>
  <key>WorkingDirectory</key><string>$DIR</string>
  $ENVBLK
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$DIR/logs-wake.log</string>
  <key>StandardErrorPath</key><string>$DIR/logs-wake.log</string>
</dict></plist>
PLIST
launchctl unload "$LA/com.brina.server.plist" 2>/dev/null || true
launchctl unload "$LA/com.brina.morningwake.plist" 2>/dev/null || true
launchctl load "$LA/com.brina.server.plist"
launchctl load "$LA/com.brina.morningwake.plist"
echo "BRINA is always-on: server + morning watcher start at login and self-restart."
echo "Leave the Mac plugged in with the lid open overnight so she can wake the room."
echo "Undo anytime: launchctl unload ~/Library/LaunchAgents/com.brina.server.plist (and the morningwake one)."
