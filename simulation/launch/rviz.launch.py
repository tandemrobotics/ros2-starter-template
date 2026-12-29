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


from better_launch import BetterLaunch, launch_this
from robot_boot.launch_policy import TF_REMAPS
from robot_boot.zenoh_router import ensure_zenoh_router
from robot_machines.machine import load_machine


@launch_this(use_sim_time=True)
def rviz(robot: str = 'jiro-2'):
    bl = BetterLaunch()
    ensure_zenoh_router(bl)
    with bl.group(load_machine(robot).namespace):
        bl.node(
            package='rviz2',
            executable='rviz2',
            name='rviz',
            cmd_args=['-d', bl.find('robot_simulation', 'simulation.rviz', subdir='config')],
            remaps=TF_REMAPS,
        )
