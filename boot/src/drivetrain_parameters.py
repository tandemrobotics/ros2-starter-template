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


import tempfile

from robot_boot.urdf import drive_wheel_joint_names, wheel_geometry
import yaml

CONTROLLER_PARAMETERS_BY_LIMIT = {
    'max_linear_velocity_meters_per_second': 'linear.x.max_velocity',
    'max_linear_acceleration_meters_per_second_squared': 'linear.x.max_acceleration',
    'max_linear_jerk_meters_per_second_cubed': 'linear.x.max_jerk',
    'max_angular_velocity_radians_per_second': 'angular.z.max_velocity',
    'max_angular_acceleration_radians_per_second_squared': 'angular.z.max_acceleration',
    'max_angular_jerk_radians_per_second_cubed': 'angular.z.max_jerk',
}
CONTROLLER_MANAGER_TIMEOUT_SECONDS = '60'


def drivetrain_parameters(drivetrain, urdf_path):
    wheel_separation, wheel_radius = wheel_geometry(urdf_path)
    left_wheel_names, right_wheel_names = drive_wheel_joint_names(urdf_path)
    motion_limits = drivetrain.motion_limits
    return {
        'wheel_separation': wheel_separation,
        'wheel_separation_multiplier': drivetrain.wheel_separation_multiplier,
        'wheel_radius': wheel_radius,
        'cmd_vel_timeout': drivetrain.cmd_vel_timeout_seconds,
        'left_wheel_names': left_wheel_names,
        'right_wheel_names': right_wheel_names,
        'wheels_per_side': len(left_wheel_names),
        **{controller_parameter: motion_limits[limit]
           for limit, controller_parameter in CONTROLLER_PARAMETERS_BY_LIMIT.items()
           if limit in motion_limits},
    }


def write_drivetrain_parameters_file(drivetrain, urdf_path):
    parameters = {
        '/**/diff_drive_controller': {
            'ros__parameters': drivetrain_parameters(drivetrain, urdf_path)},
    }
    with tempfile.NamedTemporaryFile(
            mode='w', prefix='drivetrain_', suffix='.yaml', delete=False) as parameters_file:
        yaml.safe_dump(parameters, parameters_file)
    return parameters_file.name
