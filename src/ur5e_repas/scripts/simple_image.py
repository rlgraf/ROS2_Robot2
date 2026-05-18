#!/usr/bin/env python3

import os
from pathlib import Path

import rclpy
from rclpy.node import Node

from sensor_msgs.msg import Image
from cv_bridge import CvBridge

import cv2


class ImageSaver(Node):

    def __init__(self):
        super().__init__('image_saver')

        self.bridge = CvBridge()

        # Create output directory
        self.save_dir = Path.home() / "ROS2_ws" / "src" / "ur5e_repas" / "camera_images"
        self.save_dir.mkdir(parents=True, exist_ok=True)

        # Subscribe to RealSense RGB topic
        self.subscription = self.create_subscription(
            Image,
            '/camera/camera/color/image_raw',
            self.image_callback,
            10
        )

        self.get_logger().info(f'Saving images to: {self.save_dir}')

    def image_callback(self, msg):
        try:
            # Convert ROS Image → OpenCV image
            frame = self.bridge.imgmsg_to_cv2(
                msg,
                desired_encoding='bgr8'
            )

            # ROS timestamp
            sec = msg.header.stamp.sec
            nanosec = msg.header.stamp.nanosec

            # Create filename
            filename = f"image_{sec}_{nanosec}.png"

            filepath = self.save_dir / filename

            # Save image
            cv2.imwrite(str(filepath), frame)

            self.get_logger().info(f'Saved: {filename}')

        except Exception as e:
            self.get_logger().error(f'Error saving image: {e}')


def main(args=None):
    rclpy.init(args=args)

    node = ImageSaver()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()