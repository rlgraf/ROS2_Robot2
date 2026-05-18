from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='ur5e_repas',
            executable='simple_image.py',
            name='simple_image',
            output='screen'
        )
    ])

