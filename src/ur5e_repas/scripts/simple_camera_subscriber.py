#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from sensor_msgs.msg import Image
from cv_bridge import CvBridge

import cv2


class SimpleCameraSubscriber(Node):

    def __init__(self):
        super().__init__('simple_camera_subscriber')

        self.bridge = CvBridge()

        # Subscribe to RealSense color topic
        self.subscription = self.create_subscription(
            Image,
            '/camera/camera/color/image_raw',
            self.image_callback,
            10
        )

        self.get_logger().info('Camera subscriber node started')

    def image_callback(self, msg):
        try:
            # Convert ROS Image → OpenCV image
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

            # Show the image
            cv2.imshow("Camera Feed", frame)
            cv2.waitKey(1)

        except Exception as e:
            self.get_logger().error(f'Error converting image: {e}')


def main(args=None):
    rclpy.init(args=args)

    node = SimpleCameraSubscriber()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()