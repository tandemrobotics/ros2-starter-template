#!/usr/bin/env python3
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


from dataclasses import dataclass
import xml.etree.ElementTree as ElementTree

from builtin_interfaces.msg import Duration
from geometry_msgs.msg import TwistStamped
import rclpy
from rclpy.duration import Duration as RosDuration
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from sensor_msgs.msg import JointState
from std_msgs.msg import String
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

NANOSECONDS_PER_SECOND = 1_000_000_000
ROBOT_DESCRIPTION_QOS = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)


@dataclass(frozen=True)
class JointLimits:
    lower_radians: float
    upper_radians: float
    velocity_radians_per_second: float

    def clamp_position(self, position_radians):
        return min(max(position_radians, self.lower_radians), self.upper_radians)

    def clamp_velocity(self, velocity_radians_per_second):
        limit = self.velocity_radians_per_second
        return min(max(velocity_radians_per_second, -limit), limit)


def joint_limits(robot_description, joint_name):
    joint = ElementTree.fromstring(robot_description).find(f"joint[@name='{joint_name}']")
    limit = joint.find('limit') if joint is not None else None
    if limit is None:
        return None
    return JointLimits(
        float(limit.get('lower')), float(limit.get('upper')), float(limit.get('velocity')))


def stepped_target(target_radians, velocity_radians_per_second, elapsed_seconds, limits):
    return limits.clamp_position(target_radians + velocity_radians_per_second * elapsed_seconds)


def duration_message(seconds):
    nanoseconds = round(seconds * NANOSECONDS_PER_SECOND)
    return Duration(
        sec=nanoseconds // NANOSECONDS_PER_SECOND, nanosec=nanoseconds % NANOSECONDS_PER_SECOND)


class TsuruLiftTeleop(Node):
    def __init__(self, **node_options):
        super().__init__('tsuru_lift_teleop', **node_options)
        self.joint_name = self.declare_parameter('joint_name', 'arm_0_lift_joint').value
        # teleop_twist_keyboard's t and b keys set linear.z to plus or minus its speed.
        self.radians_per_second_per_unit = self.declare_parameter(
            'radians_per_second_per_unit', 0.5).value
        self.command_timeout = RosDuration(seconds=self.declare_parameter(
            'command_timeout_seconds', 0.5).value)
        self.step_seconds = 1.0 / self.declare_parameter('update_rate_hz', 20.0).value
        self.limits = None
        self.measured_radians = None
        self.target_radians = None
        self.velocity_radians_per_second = 0.0
        self.last_command_time = None
        self.trajectory_publisher = self.create_publisher(
            JointTrajectory, 'tsuru_lift_controller/joint_trajectory', 10)
        self.create_subscription(
            String, 'robot_description', self.on_robot_description, ROBOT_DESCRIPTION_QOS)
        self.create_subscription(JointState, 'joint_states', self.on_joint_states, 10)
        self.create_subscription(TwistStamped, 'cmd_vel', self.on_cmd_vel, 10)
        self.create_timer(self.step_seconds, self.step)

    def on_robot_description(self, message):
        self.limits = joint_limits(message.data, self.joint_name)
        if self.limits is None:
            self.get_logger().error(f'{self.joint_name} has no limits in robot_description')

    def on_joint_states(self, message):
        if self.joint_name in message.name:
            self.measured_radians = message.position[message.name.index(self.joint_name)]

    def on_cmd_vel(self, message):
        if self.limits is None:
            return
        self.velocity_radians_per_second = self.limits.clamp_velocity(
            message.twist.linear.z * self.radians_per_second_per_unit)
        self.last_command_time = self.get_clock().now()

    def is_commanded(self):
        return (
            self.velocity_radians_per_second != 0.0
            and self.last_command_time is not None
            and self.get_clock().now() - self.last_command_time < self.command_timeout)

    def step(self):
        if not self.is_commanded():
            self.target_radians = None
            return
        if self.target_radians is None:
            if self.measured_radians is None:
                return
            self.target_radians = self.limits.clamp_position(self.measured_radians)
        self.target_radians = stepped_target(
            self.target_radians, self.velocity_radians_per_second, self.step_seconds,
            self.limits)
        point = JointTrajectoryPoint(
            positions=[self.target_radians], time_from_start=duration_message(self.step_seconds))
        self.trajectory_publisher.publish(
            JointTrajectory(joint_names=[self.joint_name], points=[point]))


def main():
    rclpy.init()
    node = TsuruLiftTeleop()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
