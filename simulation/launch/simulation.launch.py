# Copyright 2026 Mumtahin Farabi
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published
# by the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.


import os

from ament_index_python.packages import get_package_share_directory
from better_launch import BetterLaunch, launch_this
from better_launch.gazebo import GazeboBridge, spawn_topic_bridge
from robot_boot.launch_policy import include
from robot_boot.zenoh_router import ensure_zenoh_router
from robot_machines.machine import load_machine
from robot_simulation.spawn import spawn_robot

GAZEBO_TRANSPORT_ADDRESS = '127.0.0.1'
SPAWN_HEIGHT_METERS = 0.4
ROBOT_SPACING_METERS = 2.0


def available_worlds():
    worlds_directory = os.path.join(get_package_share_directory('robot_simulation'), 'worlds')
    return sorted(name.removesuffix('.sdf') for name in os.listdir(worlds_directory)
                  if name.endswith('.sdf'))


def spawn_pose(index):
    return {'x': 0.0, 'y': index * ROBOT_SPACING_METERS, 'z': SPAWN_HEIGHT_METERS, 'yaw': 0.0}


@launch_this(use_sim_time=True)
def simulation(world: str = 'office', robots: str = 'jiro-2', headless: bool = False):
    worlds = available_worlds()
    if world not in worlds:
        raise SystemExit(f'unknown world {world!r}. Worlds: {", ".join(worlds)}')
    os.environ['GZ_IP'] = GAZEBO_TRANSPORT_ADDRESS
    bl = BetterLaunch()
    ensure_zenoh_router(bl)
    include('robot_boot', 'foxglove_bridge.launch.py')
    spawn_topic_bridge(GazeboBridge.clock_bridge(), node_name='clock_bridge')
    bl.include('robot_simulation', 'gz_sim.launch.py', world=world, headless=headless)
    machines = [load_machine(name.strip()) for name in robots.split(',') if name.strip()]
    for index, machine in enumerate(machines):
        with bl.group(machine.namespace):
            spawn_robot(bl, machine, world, spawn_pose(index))
            include('robot_boot', 'twist_mux.launch.py')
