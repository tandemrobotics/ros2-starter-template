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
import threading

from ament_index_python.packages import get_package_share_directory
from better_launch import BetterLaunch, launch_this
from robot_simulation.resource_paths import gazebo_resource_path
from robot_simulation.view_control import set_view_control_sensitivity


@launch_this
def gz_sim(world: str = 'office', headless: bool = False):
    bl = BetterLaunch()
    share_directory = get_package_share_directory('robot_simulation')
    world_file = os.path.join(share_directory, 'worlds', f'{world}.sdf')
    conda_prefix = os.environ.get('CONDA_PREFIX', '')

    def gazebo_exited():
        if not bl.is_shutdown:
            bl.shutdown('gazebo exited, stopping the simulation stack')

    command = ['gz', 'sim', world_file, '-r', '-v', '4']
    env = {
        'GZ_SIM_RESOURCE_PATH': gazebo_resource_path(),
        'GZ_SIM_SYSTEM_PLUGIN_PATH': os.path.join(conda_prefix, 'lib'),
        'OGRE2_RESOURCE_PATH': os.path.join(conda_prefix, 'lib', 'OGRE-Next'),
    }
    if headless:
        command += ['-s', '--headless-rendering']
        env['DISPLAY'] = ''
    else:
        command += ['--gui-config', os.path.join(share_directory, 'gui.config')]
        threading.Thread(target=set_view_control_sensitivity, daemon=True).start()
    bl.process(command, name='gazebo', env=env, on_exit=gazebo_exited)
