"""Forward a real ROS map->robot transform to the Pi dashboard.

Run in the environment where ROS 2 SLAM is actually working (currently WSL).
The laptop and Pi must be able to reach each other on the same local Wi-Fi.
"""

import argparse
import json
import urllib.request

import rclpy
from rclpy.node import Node
from rclpy.time import Time
from tf2_ros import Buffer, TransformListener, TransformException


class PoseBridge(Node):
    def __init__(self, url: str, child_frame: str):
        super().__init__("gate2_pose_bridge")
        self.url = url.rstrip("/") + "/api/pose"
        self.child_frame = child_frame
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.timer = self.create_timer(0.5, self.forward)

    def forward(self):
        try:
            transform = self.buffer.lookup_transform("map", self.child_frame, Time())
            data = json.dumps({
                "x_m": transform.transform.translation.x,
                "y_m": transform.transform.translation.y,
            }).encode("utf-8")
            request = urllib.request.Request(
                self.url, data=data, method="POST",
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(request, timeout=0.3):
                pass
        except (TransformException, OSError):
            # Dashboard will mark the pose stale after five seconds.
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dashboard", required=True, help="e.g. http://10.42.0.1:8080")
    parser.add_argument("--child-frame", default="base_link",
                        help="actual frame carried by the LiDAR/rover")
    args = parser.parse_args()
    rclpy.init()
    node = PoseBridge(args.dashboard, args.child_frame)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
