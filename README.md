A starter template for robotics using ROS 2.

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

Install:

```sh
pixi install
```
