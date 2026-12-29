[![CI](https://github.com/tandemrobotics/ros2-starter-template/actions/workflows/ci.yml/badge.svg)](https://github.com/tandemrobotics/ros2-starter-template/actions/workflows/ci.yml)
[![ROS 2 Lyrical](https://img.shields.io/badge/ROS_2-Lyrical-22314E?logo=ros)](https://docs.ros.org/en/lyrical/)
[![Gazebo](https://img.shields.io/badge/Gazebo-Sim-F58113)](https://gazebosim.org)
[![Pixi](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/prefix-dev/pixi/main/assets/badge/v0.json)](https://pixi.prefix.dev)
[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-blue.svg)](LICENSE.md)

A starter template for robotics using ROS 2.

| | |
|-|-|
| ![jiro-2 in the Gazebo office world](assets/screenshots/gazebo.png) | ![Camera, depth, 3D and teleop panels for jiro-2](assets/screenshots/app.png) |

## Setup

Install [Pixi](https://pixi.prefix.dev):

```sh
curl -fsSL https://pixi.sh/install.sh | bash
```

Install [west](https://docs.zephyrproject.org/latest/develop/west/index.html).

```sh
pixi global install west --with jsonschema
```

Clone this repo, and navigate into it:

```sh
git clone https://github.com/tandemrobotics/ros2-starter-template; cd ros2-starter-template;
```

Fetch vendored dependencies, apply their patches and install the environment:

```sh
west update; west pa
```

Install and build:

```sh
pixi install
pixi r build
```

## Simulation

Launch robot inside world:

```sh
pixi r sim
```

Drive it from a second terminal with the keyboard:

```sh
pixi r teleop
```

Raise and lower the arm:

```sh
pixi r arm raise
pixi r arm lower
```

## Visualization

With the simulation running, view the robot, its camera and depth point cloud locally in RViz:

```sh
pixi r rviz
```

Or open [app.tandemrobotics.ca](https://app.tandemrobotics.ca) and choose **Open connection**:

![Open connection](assets/screenshots/app-open-connection.png)

Pick **Foxglove WebSocket**, keep `ws://localhost:8765` and press **Open**:

![Foxglove WebSocket URL](assets/screenshots/app-websocket-url.png)

Under **Layouts**, choose **Import from file...** and pick [`assets/app-layouts/jiro-2.json`](assets/app-layouts/jiro-2.json):

![Import a layout from file](assets/screenshots/app-import-layout.png)

To look at the robot model without running anything, open [f3d.app/viewer](https://f3d.app/viewer/) and drop in [`assets/meshes/jiro-2.glb`](assets/meshes/jiro-2.glb):

![jiro-2.glb in the f3d web viewer](assets/screenshots/f3d-viewer.png)
