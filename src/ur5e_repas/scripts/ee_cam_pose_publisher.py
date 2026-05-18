#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from std_msgs.msg import Float64MultiArray
from geometry_msgs.msg import TransformStamped

import tf2_ros
from tf_transformations import euler_from_quaternion, quaternion_from_euler


class EECameraPosePublisher(Node):
    def __init__(self):
        super().__init__("ee_camera_pose_publisher")

        self.base_frame = self.declare_parameter("base_frame", "base_link").value
        self.ee_frame = self.declare_parameter("ee_frame", "tool0").value
        self.camera_frame = self.declare_parameter("camera_frame", "camera_link").value

        self.camera_x = self.declare_parameter("camera_x", 0.00).value
        self.camera_y = self.declare_parameter("camera_y", -0.057).value
        self.camera_z = self.declare_parameter("camera_z", 0.043).value
        self.camera_roll = self.declare_parameter("camera_roll", 0.0).value
        self.camera_pitch = self.declare_parameter("camera_pitch", 0.0).value
        self.camera_yaw = self.declare_parameter("camera_yaw", 0.0).value

        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)
        self.static_broadcaster = tf2_ros.StaticTransformBroadcaster(self)

        self.ee_pub = self.create_publisher(Float64MultiArray, "/tool0_pose_6d", 10)
        self.camera_pub = self.create_publisher(Float64MultiArray, "/camera_pose_6d", 10)

        self.publish_static_camera_transform()

        # Runs once every 10 seconds
        self.timer = self.create_timer(10.0, self.timer_callback)

        self.get_logger().info(
            f"Publishing poses relative to {self.base_frame}"
        )

    def publish_static_camera_transform(self):
        tf_msg = TransformStamped()

        tf_msg.header.stamp = self.get_clock().now().to_msg()
        tf_msg.header.frame_id = self.ee_frame
        tf_msg.child_frame_id = self.camera_frame

        tf_msg.transform.translation.x = self.camera_x
        tf_msg.transform.translation.y = self.camera_y
        tf_msg.transform.translation.z = self.camera_z

        q = quaternion_from_euler(
            self.camera_roll,
            self.camera_pitch,
            self.camera_yaw
        )

        tf_msg.transform.rotation.x = q[0]
        tf_msg.transform.rotation.y = q[1]
        tf_msg.transform.rotation.z = q[2]
        tf_msg.transform.rotation.w = q[3]

        self.static_broadcaster.sendTransform(tf_msg)

        self.get_logger().info(
            f"Broadcasting static TF: {self.ee_frame} -> {self.camera_frame}, "
            f"xyz=({self.camera_x}, {self.camera_y}, {self.camera_z}), "
            f"rpy=({self.camera_roll}, {self.camera_pitch}, {self.camera_yaw})"
        )

    def transform_to_xyz_rpy(self, tf_msg):
        t = tf_msg.transform.translation
        q = tf_msg.transform.rotation

        roll, pitch, yaw = euler_from_quaternion([
            q.x,
            q.y,
            q.z,
            q.w
        ])

        return [
            t.x,
            t.y,
            t.z,
            roll,
            pitch,
            yaw
        ]

    def get_pose_6d(self, frame_name):
        tf_msg = self.tf_buffer.lookup_transform(
            self.base_frame,
            frame_name,
            rclpy.time.Time()
        )

        return self.transform_to_xyz_rpy(tf_msg)

    def publish_pose(self, publisher, pose_6d):
        msg = Float64MultiArray()
        msg.data = pose_6d
        publisher.publish(msg)

    def timer_callback(self):
        try:
            ee_pose = self.get_pose_6d(self.ee_frame)
            camera_pose = self.get_pose_6d(self.camera_frame)

            self.publish_pose(self.ee_pub, ee_pose)
            self.publish_pose(self.camera_pub, camera_pose)

            self.get_logger().info(
                "\n--- Pose Update ---\n"
                f"End Effector ({self.ee_frame}) relative to {self.base_frame}:\n"
                f"  x={ee_pose[0]:.4f}, y={ee_pose[1]:.4f}, z={ee_pose[2]:.4f}\n"
                f"  roll={ee_pose[3]:.4f}, pitch={ee_pose[4]:.4f}, yaw={ee_pose[5]:.4f}\n"
                f"Camera ({self.camera_frame}) relative to {self.base_frame}:\n"
                f"  x={camera_pose[0]:.4f}, y={camera_pose[1]:.4f}, z={camera_pose[2]:.4f}\n"
                f"  roll={camera_pose[3]:.4f}, pitch={camera_pose[4]:.4f}, yaw={camera_pose[5]:.4f}"
            )

        except Exception as e:
            self.get_logger().warn(
                f"Could not publish poses: {e}",
                throttle_duration_sec=10.0
            )


def main(args=None):
    rclpy.init(args=args)
    node = EECameraPosePublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()