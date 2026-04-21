#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PointStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

class InteractiveWaypointFollower(Node):
    def __init__(self):
        super().__init__('interactive_waypoint_follower')
        self.navigator = BasicNavigator()
        
        self.navigator.waitUntilNav2Active(localizer='robot_localization')
        self.get_logger().info('Nav2 is ready. Waiting for Mapviz clicked points...')

        self.subscription = self.create_subscription(
            PointStamped,
            '/clicked_point',
            self.clicked_point_callback,
            10)

    def clicked_point_callback(self, msg: PointStamped):
        self.get_logger().info(f'Received GPS Waypoint: Lat {msg.point.y}, Lon {msg.point.x}')
        
        goal_pose = self.navigator.getGeoPoseStamped(
            [msg.point.y, msg.point.x],
            self.navigator.get_clock().now().to_msg()
        )

        self.navigator.goThroughPoses([goal_pose])
        self.get_logger().info('Navigating to GPS waypoint...')

def main(args=None):
    rclpy.init(args=args)
    node = InteractiveWaypointFollower()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()