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


from better_launch.convenience import read_robot_description, robot_state_publisher
from better_launch.gazebo import get_gazebo_axes_args, spawn_model
from robot_boot.arm_description import write_simulation_urdf_file_with_arms
from robot_boot.drivetrain_parameters import (
    CONTROLLER_MANAGER_TIMEOUT_SECONDS, write_drivetrain_parameters_file)
from robot_boot.launch_policy import TF_REMAPS
from robot_simulation.gz_bridges import spawn_camera_bridges

CONTROL_PARAMETERS_URI = 'package://robot_control/config/control.yaml'
TSURU_CONTROLLERS = ('tsuru_lift_controller',)
# Switches wait for Gazebo's first step, which can take longer than the spawner's 5 s default.
SWITCH_TIMEOUT_SECONDS = '30'
SERVICE_CALL_TIMEOUT_SECONDS = '60'


def spawn_robot(bl, machine, world, pose):
    urdf_path = write_simulation_urdf_file_with_arms(
        bl.find('robot_description', 'robot.sim.urdf', subdir=f'urdf/{machine.name}'),
        machine.manipulators.arms)
    control_parameters_file = bl.find('robot_control', 'control.yaml')
    drivetrain_parameters_file = write_drivetrain_parameters_file(
        machine.platform.drivetrain, urdf_path)
    robot_description = read_robot_description(None, urdf_path).replace(
        CONTROL_PARAMETERS_URI, control_parameters_file)

    # Absolute '/robot_description' escapes the per-robot group, so every robot would publish
    # its urdf to one topic and each spawn would race for whichever landed last.
    robot_state_publisher(
        robot_description,
        node_name='robot_state_publisher',
        anonymous=False,
        remaps=TF_REMAPS,
    )
    spawn_model(machine.namespace, f'/{machine.namespace}/robot_description', 'topic',
                spawn_args=get_gazebo_axes_args(**pose))

    has_arms = bool(machine.manipulators.arms)
    arm_controllers = list(TSURU_CONTROLLERS) if has_arms else []
    arm_parameter_arguments = [
        '--param-file', bl.find('robot_control', 'tsuru.yaml')] if has_arms else []
    spawner = None

    def shutdown_if_spawner_failed():
        if spawner is None:
            return
        if spawner.join() != 0 and not bl.is_shutdown:
            bl.shutdown('controller spawn failed, refusing to run an undrivable sim')

    spawner = bl.node(
        package='controller_manager',
        executable='spawner',
        name='controller_spawner',
        cmd_args=['joint_state_broadcaster', 'diff_drive_controller', *arm_controllers,
                  '--param-file', control_parameters_file,
                  '--param-file', drivetrain_parameters_file,
                  *arm_parameter_arguments,
                  '--controller-manager-timeout', CONTROLLER_MANAGER_TIMEOUT_SECONDS,
                  '--switch-timeout', SWITCH_TIMEOUT_SECONDS,
                  '--service-call-timeout', SERVICE_CALL_TIMEOUT_SECONDS,
                  '--controller-ros-args',
                  '-r ~/cmd_vel:=platform/cmd_vel -r ~/reference:=platform/cmd_vel'
                  ' -r /tf:=tf -r /tf_static:=tf_static'],
        env={'ROS_SUPER_CLIENT': 'True'},
        on_exit=shutdown_if_spawner_failed)

    spawn_camera_bridges(bl, machine, world)
