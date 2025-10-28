from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    mapping = LaunchConfiguration('mapping', default='configs/mapping.yaml')
    plc_host = LaunchConfiguration('plc_host', default='')
    plc_port = LaunchConfiguration('plc_port', default='')
    return LaunchDescription([
        DeclareLaunchArgument('mapping', default_value='configs/mapping.yaml'),
        DeclareLaunchArgument('plc_host', default_value=''),
        DeclareLaunchArgument('plc_port', default_value=''),
        Node(package='plc_bridge', executable='bridge', output='screen',
             parameters=[], arguments=['--mapping', mapping, '--plc_host', plc_host, '--plc_port', plc_port])
    ])
