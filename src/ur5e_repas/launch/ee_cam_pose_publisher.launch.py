from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    return LaunchDescription([

        Node(
            package='ur5e_repas',
            executable='ee_cam_pose_publisher.py',
            name='ee_camera_pose_publisher',
            output='screen',
            parameters=[
                {
                    'base_frame': 'base_link',
                    'ee_frame': 'tool0',
                    'camera_frame': 'camera_link',

                    # your camera mount (same as before)
                    'camera_x': 0.00,
                    'camera_y': -0.057,
                    'camera_z': 0.043,
                    'camera_roll': 0.0,
                    'camera_pitch': 0.0,
                    'camera_yaw': 0.0,
                }
            ]
        )

    ])