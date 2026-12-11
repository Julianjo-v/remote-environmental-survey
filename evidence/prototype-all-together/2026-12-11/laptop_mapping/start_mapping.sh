#!/usr/bin/env bash
# One-press growing map on the laptop (WSL Ubuntu, ROS 2 Jazzy).
# Normally started by START_MAPPING.bat on Windows. Can also be run by hand in Ubuntu:
#   bash "/mnt/c/Users/Admin/Documents/SCHOOL/SEM 5 PROJECT/laptop_mapping/start_mapping.sh"
# Starts the same 5 things as RPLIDAR_C1_GROWING_MAP_COMMANDS.txt PART B (driver, frames,
# RF2O, SLAM Toolbox, RViz) plus, optionally, ros_pose_bridge.py to the Pi.
# Keys while running:  s + Enter = save map   q + Enter (or Ctrl+C) = stop everything
# Survey sync (needs the Pi): "Start survey" on the dashboard wipes the map and starts a fresh
# one (before that the LiDAR spins but no map is made); "Finish survey" saves the map and copies it to the Pi (~/laptop_map/map.pgm + map.yaml),
# so "Send to watch" uses the map of that survey. One-time setup for the copy (no password):
#   ssh-keygen -t ed25519 -N "" -f ~/.ssh/id_ed25519 ; ssh-copy-id nukkilw@10.42.0.1
# (no "set -u": ROS setup.bash uses unset variables)

PI_URL="${PI_URL:-http://10.42.0.1:8080}"   # Pi dashboard on the RoverAP hotspot (home Wi-Fi was 10.0.0.197); empty = no pose
SERIAL="${SERIAL:-/dev/ttyUSB0}"
HERE="$(cd "$(dirname "$0")" && pwd)"
LOGS="$HOME/mapping_logs/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$LOGS"
PIDS=()
PI_SSH="${PI_SSH:-nukkilw@10.42.0.1}"     # where the finished map is copied (scp)

# Keep ROS 2 traffic inside this laptop so changing Wi-Fi (home <-> RoverAP) can't break
# discovery between the C1 driver, RF2O and SLAM.
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
source /opt/ros/jazzy/setup.bash
source "$HOME/ros2_ws/install/setup.bash"

stop_all() {
  echo; echo "Stopping everything..."
  [[ -n "$SYNC_PID" ]] && kill "$SYNC_PID" 2>/dev/null
  [[ -f "$LOGS/slam.pid" ]] && kill -INT "$(cat "$LOGS/slam.pid")" 2>/dev/null
  for p in "${PIDS[@]}"; do kill -INT "$p" 2>/dev/null; done
  sleep 3
  [[ -f "$LOGS/slam.pid" ]] && kill -TERM "$(cat "$LOGS/slam.pid")" 2>/dev/null
  for p in "${PIDS[@]}"; do kill -TERM "$p" 2>/dev/null; done
  echo "Stopped. Logs: $LOGS"
  exit 0
}
trap stop_all INT TERM

start() {  # start <name> <command...>
  local name=$1; shift
  "$@" >"$LOGS/$name.log" 2>&1 &
  PIDS+=($!)
  echo "  started $name (log: $LOGS/$name.log)"
}

# SLAM params: create the base_link copy once if it doesn't exist (same as PART A)
PARAMS="$HOME/mapper_params_handheld.yaml"
if [[ ! -f "$PARAMS" ]]; then
  cp "$(ros2 pkg prefix slam_toolbox)/share/slam_toolbox/config/mapper_params_online_async.yaml" "$PARAMS"
  sed -i 's/base_frame: base_footprint/base_frame: base_link/' "$PARAMS"
  echo "Created $PARAMS"
fi

echo "Waiting for the C1 at $SERIAL (the Windows launcher attaches it)..."
for i in $(seq 1 60); do [[ -e "$SERIAL" ]] && break; sleep 1; done
if [[ ! -e "$SERIAL" ]]; then
  echo "ERROR: $SERIAL not found after 60 s. Is the C1 plugged in and attached (usbipd)?"
  read -rp "Press Enter to close." _; exit 1
fi
echo "C1 found."

echo "Starting mapping:"
start 1_c1_driver ros2 launch sllidar_ros2 sllidar_c1_launch.py serial_port:="$SERIAL"
sleep 4
start 2_frames ros2 run tf2_ros static_transform_publisher --x 0 --y 0 --z 0 \
  --roll 0 --pitch 0 --yaw 0 --frame-id base_link --child-frame-id laser
start 3_rf2o ros2 launch rf2o_laser_odometry rf2o_laser_odometry.launch.py
sleep 2
start_slam() {  # SLAM is started on its own so a new survey can restart it (fresh map)
  ros2 launch slam_toolbox online_async_launch.py use_sim_time:=false \
    slam_params_file:="$PARAMS" >>"$LOGS/4_slam.log" 2>&1 &
  echo $! >"$LOGS/slam.pid"
}
if [[ -n "$PI_URL" ]]; then
  echo "  4_slam waits: the map starts when you press Start survey on the dashboard."
else
  start_slam
  echo "  started 4_slam (log: $LOGS/4_slam.log)"
fi
sleep 3
start 5_rviz rviz2 -d "$HERE/growing_map.rviz"

if [[ -n "$PI_URL" ]]; then
  # Wait for the Pi program (gate2_pi.py) instead of checking only once, so the
  # start order no longer matters. Gives up after 2 minutes (mapping still runs).
  echo "  Waiting for the Pi at $PI_URL (start gate2_pi.py on the Pi if not done)..."
  for i in $(seq 1 60); do
    curl -s -m 2 "$PI_URL/api/status" >/dev/null && break
    sleep 2
  done
  if curl -s -m 3 "$PI_URL/api/status" >/dev/null; then
    start 6_pose_to_pi python3 "$HERE/../pi_gate2_controller/ros_pose_bridge.py" \
      --dashboard "$PI_URL" --child-frame base_link
    echo "  Pi reachable at $PI_URL: live position is being sent for gas pings."
  else
    echo "  NOTE: Pi not reachable at $PI_URL, so no gas pings this run (mapping still works)."
    echo "        Start gate2_pi.py on the Pi, or set PI_URL, then restart."
    echo "  Mapping starts now instead (no survey buttons without the Pi)."
    start_slam
  fi
fi

# --- Survey sync: follow the dashboard's Start/Finish survey buttons ---
stop_slam() {
  [[ -f "$LOGS/slam.pid" ]] || return
  kill -INT "$(cat "$LOGS/slam.pid")" 2>/dev/null; sleep 3
  kill -TERM "$(cat "$LOGS/slam.pid")" 2>/dev/null; sleep 1
  rm -f "$LOGS/slam.pid"
}

survey_sync() {
  local was=""
  while true; do
    local now="unknown"
    if st=$(curl -s -m 2 "$PI_URL/api/status"); then
      if echo "$st" | grep -q '"survey_active": *true'; then now=on; else now=off; fi
    fi
    if [[ ( "$was" == "off" || "$was" == "" ) && "$now" == "on" ]]; then
      echo; echo ">> Survey started on the dashboard: starting a fresh map..."
      stop_slam
      start_slam
      echo ">> Fresh map started. Wait until the dashboard shows Pose numbers before saving points."
    elif [[ "$was" == "on" && "$now" == "off" ]]; then
      echo; echo ">> Survey finished: saving the map and sending it to the Pi..."
      out="$LOGS/survey_map_$(date +%H%M%S)"
      if ros2 run nav2_map_server map_saver_cli -f "$out" --fmt pgm >"$LOGS/map_save.log" 2>&1; then
        sed -i "s|^image:.*|image: map.pgm|" "$out.yaml"
        if scp -q -o BatchMode=yes -o ConnectTimeout=5 "$out.pgm" "$PI_SSH:laptop_map/map.pgm" \
           && scp -q -o BatchMode=yes -o ConnectTimeout=5 "$out.yaml" "$PI_SSH:laptop_map/map.yaml"; then
          echo ">> Map sent to the Pi. You can press 'Send finished map to watch' now."
        else
          echo ">> Map saved ($out.pgm) but NOT copied to the Pi. Do the one-time key setup:"
          echo "     ssh-keygen -t ed25519 -N \"\" -f ~/.ssh/id_ed25519 ; ssh-copy-id $PI_SSH"
        fi
      else
        echo ">> Map save failed; see $LOGS/map_save.log"
      fi
      stop_slam
      echo ">> Mapping paused (LiDAR still spinning). Press Start survey for a new map."
    fi
    [[ "$now" != "unknown" ]] && was=$now
    sleep 1
  done
}
SYNC_PID=""
if [[ -n "$PI_URL" ]]; then
  survey_sync &
  SYNC_PID=$!
  echo "  Survey sync on: Start survey = fresh map, Finish survey = map copied to the Pi."
fi

echo
echo "Running. RViz opens with the map (walk slowly, keep the C1 level)."
echo "   s + Enter : save the map now (~/room_map_<time>.pgm/.yaml)"
echo "   q + Enter : stop everything (Ctrl+C works too)"
while true; do
  read -r key || stop_all
  case "$key" in
    s|S)
      out="$HOME/room_map_$(date +%Y%m%d_%H%M%S)"
      ros2 run nav2_map_server map_saver_cli -f "$out" --fmt pgm >"$LOGS/map_save.log" 2>&1 \
        && echo "Saved $out.pgm and $out.yaml (Windows: \\\\wsl\$\\Ubuntu-24.04$out.*)" \
        || echo "Map save failed; see $LOGS/map_save.log"
      ;;
    q|Q) stop_all ;;
    *) echo "s = save map, q = quit" ;;
  esac
done
