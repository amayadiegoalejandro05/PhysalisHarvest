"""Transporte de diagnóstico local, independiente de los contratos del robot."""
import argparse
import math

import rclpy
from geometry_msgs.msg import PointStamped
from rclpy.node import Node

TOPIC = '/vision_diagnostico/xyz'


class PointPublisher(Node):
    def __init__(self):
        super().__init__('xyz_diagnostic_publisher')
        self.output = self.create_publisher(PointStamped, TOPIC, 10)

    def publish_xyz(self, xyz, frame, stamp_ns):
        if not frame or stamp_ns <= 0 or not all(map(math.isfinite, xyz)):
            raise ValueError('XYZ, marco o timestamp inválido')
        message = PointStamped()
        message.header.frame_id = frame
        message.header.stamp.sec, message.header.stamp.nanosec = divmod(stamp_ns, 10**9)
        message.point.x, message.point.y, message.point.z = xyz
        self.output.publish(message)


def publisher():
    parser = argparse.ArgumentParser()
    parser.add_argument('xyz', nargs=3, type=float)
    parser.add_argument('--stamp-ns', type=int, required=True)
    parser.add_argument('--frame', required=True)
    args = parser.parse_args()
    rclpy.init(args=[])
    node = PointPublisher()
    try:
        import time
        deadline = time.monotonic() + 5
        while not node.output.get_subscription_count() and time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=.1)
        if not node.output.get_subscription_count():
            raise SystemExit('Sin receptor ROS 2')
        node.publish_xyz(args.xyz, args.frame, args.stamp_ns)
        rclpy.spin_once(node, timeout_sec=.25)
    finally:
        node.destroy_node()
        rclpy.shutdown()


def receiver():
    rclpy.init()
    node = Node('xyz_diagnostic_receiver')

    def receive(message):
        point, header = message.point, message.header
        print(f'{header.frame_id} {header.stamp.sec}.{header.stamp.nanosec:09d} '
              f'{point.x:.9f} {point.y:.9f} {point.z:.9f} m', flush=True)

    subscription = node.create_subscription(PointStamped, TOPIC, receive, 10)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_subscription(subscription)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
