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
from ament_index_python.search_paths import get_search_paths


def gazebo_resource_path():
    share_directory = get_package_share_directory('robot_simulation')
    directories = [
        os.environ.get('GZ_SIM_RESOURCE_PATH', ''),
        os.path.join(share_directory, 'worlds'),
        os.path.join(share_directory, 'models'),
        *(os.path.join(prefix, 'share') for prefix in get_search_paths()),
    ]
    return os.pathsep.join(directory for directory in directories if directory)
