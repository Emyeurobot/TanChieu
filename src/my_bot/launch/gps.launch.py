import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    # Lấy đường dẫn tới file cấu hình của package my_bot
    pkg_dir = get_package_share_directory('my_bot')
    rl_params_file = os.path.join(pkg_dir, 'config', 'dual_ekf_navsat.yaml')

    return LaunchDescription([
        # Node EKF thứ nhất: Tính toán Odom cục bộ (Từ Wheel Odom + IMU)
        Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node_odom',
            output='screen',
            parameters=[rl_params_file],
            remappings=[('odometry/filtered', 'odometry/local')]
        ),
        # Node EKF thứ hai: Tính toán Odom toàn cục (Từ Wheel Odom + IMU + GPS)
        Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node_map',
            output='screen',
            parameters=[rl_params_file],
            remappings=[('odometry/filtered', 'odometry/global')]
        ),
        # Node chuyển đổi GPS thành Odom toàn cục
        Node(
            package='robot_localization',
            executable='navsat_transform_node',
            name='navsat_transform',
            output='screen',
            parameters=[rl_params_file],
            remappings=[('imu', 'imu/data'),
                        ('gps/fix', 'gps/fix'),
                        ('gps/filtered', 'gps/filtered'),
                        ('odometry/gps', 'odometry/gps'),
                        ('odometry/filtered', 'odometry/global')]
        )
    ])