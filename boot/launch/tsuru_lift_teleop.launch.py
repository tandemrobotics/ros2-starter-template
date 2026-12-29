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
from robot_boot.launch_policy import RESPAWN


@launch_this
def tsuru_lift_teleop(arm: str = 'arm_0', cmd_vel: str = 'platform/cmd_vel'):
    bl = BetterLaunch()
    bl.node(
        package='robot_navigation',
        executable='tsuru_lift_teleop',
        name=f'{arm}_lift_teleop',
        params={'joint_name': f'{arm}_lift_joint'},
        remaps={'cmd_vel': cmd_vel},
        **RESPAWN,
    )
