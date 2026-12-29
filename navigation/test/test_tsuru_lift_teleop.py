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


from geometry_msgs.msg import TwistStamped
import pytest
from rclpy.duration import Duration
from sensor_msgs.msg import JointState
from std_msgs.msg import String

LIFT_JOINT = 'arm_0_lift_joint'
REST_RADIANS = -0.2768
RAISED_RADIANS = 1.295
ROBOT_DESCRIPTION = f"""<robot name="robot">
  <joint name="{LIFT_JOINT}" type="revolute">
    <limit lower="{REST_RADIANS}" upper="{RAISED_RADIANS}" effort="10" velocity="1.0"/>
  </joint>
</robot>"""


def twist(lift):
    message = TwistStamped()
    message.twist.linear.z = lift
    return message


def joint_state(position_radians):
    return JointState(name=[LIFT_JOINT], position=[position_radians])


def ready(node, position_radians=REST_RADIANS):
    node.on_robot_description(String(data=ROBOT_DESCRIPTION))
    node.on_joint_states(joint_state(position_radians))
    published = []
    node.trajectory_publisher.publish = published.append
    return published


def test_limits_come_from_the_lift_joint_in_the_urdf(tsuru_lift_teleop):
    limits = tsuru_lift_teleop.joint_limits(ROBOT_DESCRIPTION, LIFT_JOINT)
    assert (limits.lower_radians, limits.upper_radians, limits.velocity_radians_per_second) == (
        REST_RADIANS, RAISED_RADIANS, 1.0)


def test_a_joint_without_limits_has_none(tsuru_lift_teleop):
    assert tsuru_lift_teleop.joint_limits(ROBOT_DESCRIPTION, 'arm_0_other_joint') is None


@pytest.mark.parametrize('target, velocity, expected', [
    (0.0, 0.5, 0.025),
    (RAISED_RADIANS - 0.01, 0.5, RAISED_RADIANS),
    (REST_RADIANS + 0.01, -0.5, REST_RADIANS),
])
def test_the_target_steps_at_the_commanded_rate_within_the_limits(
        tsuru_lift_teleop, target, velocity, expected):
    limits = tsuru_lift_teleop.joint_limits(ROBOT_DESCRIPTION, LIFT_JOINT)
    assert tsuru_lift_teleop.stepped_target(target, velocity, 0.05, limits) == pytest.approx(
        expected)


def test_t_raises_the_lift_from_where_it_is(tsuru_lift_teleop_node):
    published = ready(tsuru_lift_teleop_node, position_radians=0.0)
    tsuru_lift_teleop_node.on_cmd_vel(twist(1.0))
    tsuru_lift_teleop_node.step()
    trajectory = published[0]
    assert trajectory.joint_names == [LIFT_JOINT]
    assert trajectory.points[0].positions[0] == pytest.approx(0.025)
    assert trajectory.points[0].time_from_start.nanosec == 50_000_000


def test_b_at_rest_never_commands_past_the_lower_limit(tsuru_lift_teleop_node):
    published = ready(tsuru_lift_teleop_node)
    tsuru_lift_teleop_node.on_cmd_vel(twist(-1.0))
    for _ in range(5):
        tsuru_lift_teleop_node.step()
    assert {trajectory.points[0].positions[0] for trajectory in published} == {REST_RADIANS}


def test_the_lift_speed_never_exceeds_the_joint_velocity_limit(tsuru_lift_teleop_node):
    published = ready(tsuru_lift_teleop_node, position_radians=0.0)
    tsuru_lift_teleop_node.on_cmd_vel(twist(10.0))
    tsuru_lift_teleop_node.step()
    assert published[0].points[0].positions[0] == pytest.approx(0.05)


def test_any_other_key_holds_the_lift(tsuru_lift_teleop_node):
    published = ready(tsuru_lift_teleop_node, position_radians=0.0)
    tsuru_lift_teleop_node.on_cmd_vel(twist(0.0))
    tsuru_lift_teleop_node.step()
    assert published == []


def test_releasing_the_key_holds_the_lift_once_the_command_goes_stale(tsuru_lift_teleop_node):
    published = ready(tsuru_lift_teleop_node, position_radians=0.0)
    tsuru_lift_teleop_node.on_cmd_vel(twist(1.0))
    tsuru_lift_teleop_node.last_command_time -= Duration(seconds=1.0)
    tsuru_lift_teleop_node.step()
    assert published == []


def test_each_press_starts_from_where_the_lift_is_now(tsuru_lift_teleop_node):
    published = ready(tsuru_lift_teleop_node, position_radians=0.0)
    tsuru_lift_teleop_node.on_cmd_vel(twist(1.0))
    tsuru_lift_teleop_node.step()
    tsuru_lift_teleop_node.on_cmd_vel(twist(0.0))
    tsuru_lift_teleop_node.step()
    tsuru_lift_teleop_node.on_joint_states(joint_state(0.5))
    tsuru_lift_teleop_node.on_cmd_vel(twist(1.0))
    tsuru_lift_teleop_node.step()
    assert published[-1].points[0].positions[0] == pytest.approx(0.525)


def test_nothing_moves_before_the_urdf_and_joint_state_arrive(tsuru_lift_teleop_node):
    published = []
    tsuru_lift_teleop_node.trajectory_publisher.publish = published.append
    tsuru_lift_teleop_node.on_cmd_vel(twist(1.0))
    tsuru_lift_teleop_node.step()
    assert published == []
