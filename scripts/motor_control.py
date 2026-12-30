
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import RPi.GPIO as GPIO


class MotorController(Node):

    def __init__(self):
        super().__init__('motor_controller')

        # GPIO BCM pin configuration
        self.LEFT_EN = 13
        self.RIGHT_EN = 12

        self.LEFT_BACKWARD = 5
        self.LEFT_FORWARD = 6

        self.RIGHT_FORWARD = 16
        self.RIGHT_BACKWARD = 20

        # PWM settings
        self.PWM_FREQUENCY = 100
        self.MIN_PWM = 35
        self.MAX_PWM = 60

        # Smooth acceleration settings
        self.RAMP_STEP = 3.0
        self.RAMP_INTERVAL = 0.05

        self.current_left = 0.0
        self.current_right = 0.0

        self.target_left = 0.0
        self.target_right = 0.0

        self.last_cmd_time = self.get_clock().now()

        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)

        pins = [
            self.LEFT_EN, self.RIGHT_EN,
            self.LEFT_BACKWARD, self.LEFT_FORWARD,
            self.RIGHT_FORWARD, self.RIGHT_BACKWARD
        ]

        for pin in pins:
            GPIO.setup(pin, GPIO.OUT)

        self.left_pwm = GPIO.PWM(
            self.LEFT_EN, self.PWM_FREQUENCY
        )
        self.right_pwm = GPIO.PWM(
            self.RIGHT_EN, self.PWM_FREQUENCY
        )

        self.left_pwm.start(0)
        self.right_pwm.start(0)

        self.subscription = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.cmd_vel_callback,
            10
        )

        self.timer = self.create_timer(
            self.RAMP_INTERVAL,
            self.update_motors
        )

        self.get_logger().info(
            'Smooth L298N Motor Controller Started'
        )
        self.get_logger().info('Listening to /cmd_vel')

    def cmd_vel_callback(self, msg):

        linear_x = msg.linear.x
        angular_z = msg.angular.z

        base_speed = -linear_x * 300.0
        turn_speed = -angular_z * 150.0

        self.target_left = base_speed - turn_speed
        self.target_right = base_speed + turn_speed

        self.target_left = max(
            -100.0, min(100.0, self.target_left)
        )
        self.target_right = max(
            -100.0, min(100.0, self.target_right)
        )

        self.last_cmd_time = self.get_clock().now()

    def ramp_value(self, current, target):

        if current < target:
            return min(current + self.RAMP_STEP, target)

        if current > target:
            return max(current - self.RAMP_STEP, target)

        return current

    def set_motor(self, speed, forward_pin, backward_pin, pwm):

        if abs(speed) < 1:
            GPIO.output(forward_pin, GPIO.LOW)
            GPIO.output(backward_pin, GPIO.LOW)
            pwm.ChangeDutyCycle(0)
            return

        if speed > 0:
            GPIO.output(forward_pin, GPIO.HIGH)
            GPIO.output(backward_pin, GPIO.LOW)
        else:
            GPIO.output(forward_pin, GPIO.LOW)
            GPIO.output(backward_pin, GPIO.HIGH)

        duty = max(self.MIN_PWM, abs(speed))
        duty = min(duty, self.MAX_PWM)

        pwm.ChangeDutyCycle(duty)

    def update_motors(self):

        elapsed = (
            self.get_clock().now() - self.last_cmd_time
        ).nanoseconds / 1e9

        # Stop when command input is lost
        if elapsed > 0.5:
            self.target_left = 0.0
            self.target_right = 0.0

        self.current_left = self.ramp_value(
            self.current_left, self.target_left
        )
        self.current_right = self.ramp_value(
            self.current_right, self.target_right
        )

        self.set_motor(
            self.current_left,
            self.LEFT_FORWARD,
            self.LEFT_BACKWARD,
            self.left_pwm
        )

        self.set_motor(
            self.current_right,
            self.RIGHT_FORWARD,
            self.RIGHT_BACKWARD,
            self.right_pwm
        )

    def stop_motors(self):

        self.current_left = 0.0
        self.current_right = 0.0
        self.target_left = 0.0
        self.target_right = 0.0

        self.left_pwm.ChangeDutyCycle(0)
        self.right_pwm.ChangeDutyCycle(0)

        GPIO.output(self.LEFT_FORWARD, GPIO.LOW)
        GPIO.output(self.LEFT_BACKWARD, GPIO.LOW)
        GPIO.output(self.RIGHT_FORWARD, GPIO.LOW)
        GPIO.output(self.RIGHT_BACKWARD, GPIO.LOW)

    def destroy_node(self):

        self.stop_motors()
        self.left_pwm.stop()
        self.right_pwm.stop()
        GPIO.cleanup()

        super().destroy_node()


def main(args=None):

    rclpy.init(args=args)
    controller = MotorController()

    try:
        rclpy.spin(controller)
    except KeyboardInterrupt:
        pass
    finally:
        controller.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
