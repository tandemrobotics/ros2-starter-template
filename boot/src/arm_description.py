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


import xml.etree.ElementTree as ElementTree

from robot_boot.launch_policy import write_tempfile
import xacro


def origin_element(arm):
    xyz = ' '.join(str(value) for value in arm.xyz)
    rpy = ' '.join(str(value) for value in arm.rpy)
    return f'<origin xyz="{xyz}" rpy="{rpy}"/>'


def tsuru_xacro_fragment(arm):
    return f"""
  <xacro:include filename="$(find robot_description)/urdf/tsuru/tsuru.urdf.xacro"/>
  <xacro:tsuru name="{arm.name}" parent="{arm.parent}" sim_gazebo="true" namespace="">
    {origin_element(arm)}
  </xacro:tsuru>"""


def write_simulation_urdf_file_with_arms(urdf_path, arms):
    if not arms:
        return urdf_path
    robot_name = ElementTree.parse(urdf_path).getroot().get('name')
    wrapper_xacro = (
        f'<robot name="{robot_name}" xmlns:xacro="http://www.ros.org/wiki/xacro">\n'
        f'  <xacro:include filename="{urdf_path}"/>'
        f'{"".join(tsuru_xacro_fragment(arm) for arm in arms)}\n'
        '</robot>\n')
    document = xacro.parse(wrapper_xacro)
    xacro.init_stacks(None)
    xacro.process_doc(document)
    return write_tempfile(document.toprettyxml(indent='  '), '.urdf')
