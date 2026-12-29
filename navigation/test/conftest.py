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


import importlib.util
import os

import pytest
import rclpy

SOURCE_DIRECTORY = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src'))


def load_module(module_name):
    path = os.path.join(SOURCE_DIRECTORY, f'{module_name}.py')
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope='session', autouse=True)
def ros_context():
    owns_context = not rclpy.ok()
    if owns_context:
        rclpy.init()
    yield
    if owns_context and rclpy.ok():
        rclpy.shutdown()


@pytest.fixture(scope='session')
def tsuru_lift_teleop():
    return load_module('tsuru_lift_teleop')


@pytest.fixture
def tsuru_lift_teleop_node(tsuru_lift_teleop):
    node = tsuru_lift_teleop.TsuruLiftTeleop()
    yield node
    node.destroy_node()
