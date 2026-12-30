
# Swarm Robots – ROS 2 Based Autonomous Mobile Robot with LiDAR Obstacle Avoidance

## Project Overview

This project focuses on developing an autonomous mobile robot using ROS 2 and LiDAR-based obstacle detection.

The robot uses real-time LiDAR scan data to identify obstacles and make movement decisions. It adjusts its speed and turning direction to navigate around obstacles.

## Objectives

- Develop an autonomous mobile robot using ROS 2.
- Integrate LiDAR for environmental sensing.
- Detect obstacles using real-time LaserScan data.
- Implement obstacle avoidance behaviour.
- Control DC motors through an L298N motor driver.
- Visualize LiDAR data using RViz2.

## Hardware Requirements

- Raspberry Pi 4
- YDLIDAR sensor
- L298N motor driver
- DC geared motors
- Robot chassis and wheels
- Battery and power connections

## Software Requirements

- Ubuntu 22.04
- ROS 2 Humble
- Python 3
- RViz2
- YDLIDAR ROS 2 Driver
- RPi.GPIO

## System Architecture

1. LiDAR scans the surrounding environment.
2. LaserScan data is published on the `/scan` topic.
3. The obstacle avoidance node processes the scan data.
4. The controller determines the required linear and angular velocity.
5. Velocity commands are published on `/cmd_vel`.
6. The motor controller receives velocity commands.
7. The L298N driver controls the left and right motors.

## Main Features

- Real-time LiDAR-based obstacle detection.
- Front, left and right obstacle distance analysis.
- Adaptive forward speed.
- Direction-based obstacle avoidance.
- Smooth acceleration and deceleration.
- ROS 2 topic-based communication.
- RViz2 LiDAR visualization.

## ROS 2 Packages

- `bumpy_firmware` – Motor controller.
- `bumpy_navigation` – Obstacle avoidance.
- `ydlidar_ros2_driver` – LiDAR driver.
- `ydlidar_sdk` – LiDAR communication library.

## Project Execution

### 1. Start LiDAR

```bash
source /opt/ros/humble/setup.bash
source ~/bumpy_ws/install/setup.bash
ros2 launch ydlidar_ros2_driver ydlidar_launch.py
```

### 2. Start Motor Controller

```bash
source /opt/ros/humble/setup.bash
source ~/bumpy_ws/install/setup.bash
ros2 run bumpy_firmware control
```

### 3. Start Obstacle Avoidance

```bash
source /opt/ros/humble/setup.bash
source ~/bumpy_ws/install/setup.bash
ros2 run bumpy_navigation obstacle_avoidance
```

### 4. Start RViz2

```bash
source /opt/ros/humble/setup.bash
rviz2
```

Set the Fixed Frame to `laser_frame` and add the `/scan` LaserScan topic.

## Project Outcome

Developed a ROS 2 based mobile robot system integrating LiDAR sensing, motor control and reactive obstacle avoidance with adaptive speed and smooth turning behaviour.

## Future Improvements

- SLAM-based environment mapping.
- Autonomous path planning.
- Navigation using Nav2.
- Improved obstacle detection and localization.

## Author

**Seshanth T.**

M.Tech – Robotics and Artificial Intelligence
