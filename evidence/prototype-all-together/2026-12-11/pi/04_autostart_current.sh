#!/usr/bin/env bash
# Start the camera and the survey program automatically every time the Pi boots.
# Uses exactly the commands that worked on 2026-12-11 (laptop does the LiDAR map).
#
#   sudo bash 04_autostart_current.sh            install + start now
#   sudo bash 04_autostart_current.sh remove     stop and remove (back to manual)
#
# Afterwards:
#   live log of the survey program : journalctl -u rover-gate2 -f
#   restart after copying new code : sudo systemctl restart rover-gate2
#   stop both for manual testing   : sudo systemctl stop rover-gate2 rover-fpv
set -e
if [[ $EUID -ne 0 ]]; then echo "Run with sudo." >&2; exit 1; fi
RUN_USER="${SUDO_USER:-nukkilw}"
H="$(getent passwd "$RUN_USER" | cut -d: -f6)"

if [[ "${1:-}" == "remove" ]]; then
  systemctl disable --now rover-gate2.service rover-fpv.service 2>/dev/null || true
  rm -f /etc/systemd/system/rover-gate2.service /etc/systemd/system/rover-fpv.service
  systemctl daemon-reload
  echo "Removed. Start things by hand again."
  exit 0
fi

# Stop any copies started by hand, so the camera and port 8080 are free.
pkill -f fpv_stream_hw.py || true
pkill -f gate2_pi.py || true
sleep 2

cat > /etc/systemd/system/rover-fpv.service <<EOF
[Unit]
Description=Rover FPV camera (MJPEG, port 8000)
After=network-online.target NetworkManager.service

[Service]
User=$RUN_USER
SupplementaryGroups=video
WorkingDirectory=$H
ExecStart=$H/gate2-venv/bin/python $H/pi_zero2w_integration/fpv/fpv_stream_hw.py --encoder hw
KillSignal=SIGINT
Restart=always
RestartSec=3
Nice=-5

[Install]
WantedBy=multi-user.target
EOF

cat > /etc/systemd/system/rover-gate2.service <<EOF
[Unit]
Description=Rover survey program: BME680 + AI model + survey page (port 8080) + Send to watch
After=network-online.target NetworkManager.service

[Service]
User=$RUN_USER
SupplementaryGroups=i2c
WorkingDirectory=$H
ExecStart=$H/gate2-venv/bin/python $H/pi_gate2_controller/gate2_pi.py --model $H/pi_zero2w_integration/model/gas_model_armv7.eim --ei-threshold 3 --map-yaml $H/laptop_map/map.yaml --watch-url http://10.42.0.6
KillSignal=SIGINT
TimeoutStopSec=20
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now rover-fpv.service rover-gate2.service
sleep 4
systemctl --no-pager --lines=3 status rover-fpv.service rover-gate2.service || true
echo
echo "Done. Both start on every boot. Dashboard: http://10.42.0.1:8080/dash"
