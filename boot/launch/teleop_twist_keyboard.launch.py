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
import subprocess

from better_launch import BetterLaunch, launch_this
from robot_boot.zenoh_router import ZENOH_LOCAL_ROUTER_CLIENT_CONFIG_OVERRIDE
from robot_machines.machine import load_machine

TELEOP_OUTPUT_TOPIC = 'joy_teleop/cmd_vel'


@launch_this
def teleop_twist_keyboard(robot: str = 'jiro-2'):
    namespace = load_machine(robot).namespace
    os.environ['ZENOH_CONFIG_OVERRIDE'] = ZENOH_LOCAL_ROUTER_CLIENT_CONFIG_OVERRIDE
    bl = BetterLaunch()
    namespace_remap = ['-r', f'__ns:=/{namespace}'] if namespace else []
    subprocess.run([
        'ros2', 'run', 'teleop_twist_keyboard', 'teleop_twist_keyboard',
        '--ros-args',
        '--params-file', bl.find('robot_boot', 'teleop_twist_keyboard.yaml'),
        *namespace_remap,
        '-r', f'cmd_vel:={TELEOP_OUTPUT_TOPIC}',
    ])
    bl.shutdown('teleop exited')
