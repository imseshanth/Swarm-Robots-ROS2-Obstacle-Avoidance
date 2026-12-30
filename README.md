# Swarm Robots – ROS 2 Based Autonomous Mobile Robot with LiDAR Obstacle Avoidance

![Swarm Robot](robot-front.jpeg)

## Project Overview

This project focuses on developing a ROS 2 based autonomous mobile robot capable of detecting nearby obstacles using LiDAR and avoiding collisions through reactive obstacle avoidance.

The system uses ROS 2 Humble running on Ubuntu 22.04.

## Project Architecture

```text
        LiDAR Sensor
             |
             v
       /scan Topic
             |
             v
    Obstacle Avoidance
          Node
             |
             v
       /cmd_vel Topic
             |
             v
      Motor Controller
          Node
             |
             v
        Motor Driver
             |
             v
       DC Motors
```

## Hardware Requirements

- Raspberry Pi 4
- LiDAR Sensor (YDLIDAR)
- L298N Motor Driver
- DC Geared Motors
- Robot Chassis
- Power Supply

## Software Requirements

- Ubuntu 22.04 LTS
- ROS 2 Humble
- Python 3
- YDLIDAR ROS 2 Driver
- RViz2

## Repository Structure

```text
Swarm-Robots-ROS2-Obstacle-Avoidance/
│
├── README.md
├── scripts/
│   ├── motor_control.py
│   └── obstacle_avoidance.py
│
├── robot_description/
│   └── urdf/
│
└── documentation/
    ├── All Packages
    ├── Dependencies
    ├── Nodes
    └── Topics
```

## Installation

### 1. Install ROS 2 Humble

Install ROS 2 Humble on Ubuntu 22.04.

Official documentation:
https://docs.ros.org/en/humble/Installation.html

### 2. Install Required Dependencies

Update the package list:

```bash
sudo apt update
```

Install ROS 2 development tools:

```bash
sudo apt install python3-colcon-common-extensions
```

Install RViz2:

```bash
sudo apt install ros-humble-rviz2
```

Additional dependencies may be required depending on the robot configuration.

## Execution Instructions

### Terminal 1 – Start LiDAR Driver

```bash
source /opt/ros/humble/setup.bash
source ~/bumpy_ws/install/setup.bash
ros2 launch ydlidar_ros2_driver ydlidar_launch.py
```

### Terminal 2 – Start Motor Controller

```bash
source /opt/ros/humble/setup.bash
source ~/bumpy_ws/install/setup.bash
ros2 run bumpy_firmware control
```

### Terminal 3 – Start Obstacle Avoidance

```bash
source /opt/ros/humble/setup.bash
source ~/bumpy_ws/install/setup.bash
ros2 run bumpy_navigation obstacle_avoidance
```

### Terminal 4 – Visualize Using RViz2

```bash
source /opt/ros/humble/setup.bash
rviz2
```

## Main Features

- LiDAR-based obstacle detection.
- Real-time laser scan data processing.
- ROS 2 topic communication.
- Reactive obstacle avoidance.
- Motor control through velocity commands.
- Robot visualization using RViz2.

## ROS 2 Communication

| Topic | Purpose |
|---|---|
| `/scan` | LiDAR sensor data |
| `/cmd_vel` | Robot velocity commands |

## Project Outcome

The project demonstrates a ROS 2 based mobile robot architecture integrating LiDAR sensing, obstacle detection, and motor control for reactive obstacle avoidance.

## Future Improvements

- SLAM-based mapping.
- Autonomous navigation using Nav2.
- Improved obstacle detection.
- Path planning and localization.

---

**Author:** Seshanth T.  
**Domain:** Robotics and Artificial Intelligence  
**Platform:** ROS 2 Humble
