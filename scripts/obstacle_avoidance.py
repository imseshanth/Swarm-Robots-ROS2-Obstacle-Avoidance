
import math
import rclpy

from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from rclpy.qos import qos_profile_sensor_data


class ObstacleAvoidance(Node):

    def __init__(self):
        super().__init__('obstacle_avoidance')

        # Obstacle detection distances (metres)
        self.obstacle_distance = 0.65
        self.clear_distance = 0.95
        self.emergency_distance = 0.40

        # Adaptive speed settings
        self.max_forward_speed = 0.06
        self.min_forward_speed = 0.025

        self.max_turn_speed = 0.45
        self.min_turn_speed = 0.12

        # Smooth command settings
        self.linear_ramp_step = 0.008
        self.angular_ramp_step = 0.04

        self.current_linear = 0.0
        self.current_angular = 0.0

        self.target_linear = 0.0
        self.target_angular = 0.0

        self.last_scan_time = self.get_clock().now()
        self.scan_received = False

        # LiDAR subscriber
        self.scan_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            qos_profile_sensor_data
        )

        # Velocity publisher
        self.cmd_pub = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

        # Control timer
        self.timer = self.create_timer(
            0.1,
            self.control_loop
        )

        self.get_logger().info(
            'ROS 2 LiDAR Obstacle Avoidance Started'
        )

    def get_sector_distance(self, scan, min_angle, max_angle):

        distances = []

        for i, distance in enumerate(scan.ranges):

            angle = (
                scan.angle_min +
                i * scan.angle_increment
            )

            if min_angle <= angle <= max_angle:

                if (
                    math.isfinite(distance)
                    and scan.range_min <= distance <= scan.range_max
                ):
                    distances.append(distance)

        if not distances:
            return None

        return min(distances)

    def scan_callback(self, msg):

        self.last_scan_time = self.get_clock().now()
        self.scan_received = True

        # Front, left and right sectors
        front = self.get_sector_distance(
            msg, -0.40, 0.40
        )

        left = self.get_sector_distance(
            msg, 0.52, 1.57
        )

        right = self.get_sector_distance(
            msg, -1.57, -0.52
        )

        # Stop if front scan data is unavailable
        if front is None:
            self.target_linear = 0.0
            self.target_angular = 0.0
            return

        # Choose the clearer direction
        turn_direction = (
            1.0 if (left or 0.0) > (right or 0.0)
            else -1.0
        )

        # Emergency obstacle
        if front <= self.emergency_distance:

            self.target_linear = 0.0
            self.target_angular = (
                turn_direction * self.max_turn_speed
            )

        # Obstacle detected
        elif front < self.obstacle_distance:

            self.target_linear = 0.0
            self.target_angular = (
                turn_direction * self.max_turn_speed
            )

        # Nearby obstacle
        elif front < self.clear_distance:

            self.target_linear = self.min_forward_speed
            self.target_angular = (
                turn_direction * self.min_turn_speed
            )

        # Clear path
        else:

            self.target_linear = self.max_forward_speed
            self.target_angular = 0.0

    def ramp_value(self, current, target, step):

        if current < target:
            return min(current + step, target)

        if current > target:
            return max(current - step, target)

        return current

    def publish_velocity(self, linear, angular):

        msg = Twist()
        msg.linear.x = float(linear)
        msg.angular.z = float(angular)

        self.cmd_pub.publish(msg)

    def control_loop(self):

        elapsed = (
            self.get_clock().now() - self.last_scan_time
        ).nanoseconds / 1e9

        # Stop if LiDAR data is unavailable or stale
        if not self.scan_received or elapsed > 1.0:

            self.current_linear = 0.0
            self.current_angular = 0.0

            self.target_linear = 0.0
            self.target_angular = 0.0

            self.publish_velocity(0.0, 0.0)
            return

        # Smooth speed changes
        self.current_linear = self.ramp_value(
            self.current_linear,
            self.target_linear,
            self.linear_ramp_step
        )

        self.current_angular = self.ramp_value(
            self.current_angular,
            self.target_angular,
            self.angular_ramp_step
        )

        self.publish_velocity(
            self.current_linear,
            self.current_angular
        )

    def destroy_node(self):

        self.publish_velocity(0.0, 0.0)
        super().destroy_node()


def main(args=None):

    rclpy.init(args=args)
    node = ObstacleAvoidance()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.publish_velocity(0.0, 0.0)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
