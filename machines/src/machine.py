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


from pathlib import Path
from typing import Literal

from ament_index_python.packages import get_package_share_directory
from pydantic import BaseModel, ConfigDict, Field, model_validator, PrivateAttr, ValidationError
import yaml

CameraModel = Literal['orbbec_gemini_335l']
DrivetrainModel = Literal['pwm_dir']
ArmModel = Literal['tsuru']
ORBBEC_GEMINI_335L_MODEL = 'orbbec_gemini_335l'
TSURU_MODEL = 'tsuru'
MOTION_LIMIT_KEYS = (
    'max_linear_velocity_meters_per_second',
    'max_angular_velocity_radians_per_second',
    'max_linear_acceleration_meters_per_second_squared',
    'max_linear_jerk_meters_per_second_cubed',
    'max_angular_acceleration_radians_per_second_squared',
    'max_angular_jerk_radians_per_second_cubed',
)


def machines_source_directory():
    machines = Path(__file__).resolve().parents[1]
    return machines if any(machines.glob('*/robot.yaml')) else None


def machines_directory():
    return machines_source_directory() or Path(get_package_share_directory('robot_machines'))


class MachineError(Exception):
    pass


class StrictRecord(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Host(StrictRecord):
    hostname: str
    ip: str
    board: str


class System(StrictRecord):
    hosts: list[Host] = []
    namespace: str = ''


class DrivetrainSide(StrictRecord):
    pwm_pin: str | int
    dir_pin: str | int
    forward_level: bool


class Drivetrain(StrictRecord):
    model: DrivetrainModel
    left: DrivetrainSide
    right: DrivetrainSide
    pwm_frequency_hz: float = Field(gt=0)
    wheel_separation_multiplier: float = 1.0
    cmd_vel_timeout_seconds: float = 0.5
    max_linear_velocity_meters_per_second: float | None = None
    max_angular_velocity_radians_per_second: float | None = None
    max_linear_acceleration_meters_per_second_squared: float | None = None
    max_linear_jerk_meters_per_second_cubed: float | None = None
    max_angular_acceleration_radians_per_second_squared: float | None = None
    max_angular_jerk_radians_per_second_cubed: float | None = None

    @property
    def motion_limits(self):
        return {
            key: value for key in MOTION_LIMIT_KEYS
            if (value := getattr(self, key)) is not None}


class Platform(StrictRecord):
    drivetrain: Drivetrain


class Camera(StrictRecord):
    model: CameraModel
    parent: str = 'base_link'
    xyz: list[float] = [0.0, 0.0, 0.0]
    rpy: list[float] = [0.0, 0.0, 0.0]
    parameters: dict = {}
    _name: str = PrivateAttr('')

    @property
    def name(self):
        return self._name

    @property
    def has_depth(self):
        return bool(self.parameters.get('enable_depth', False))


class Sensors(StrictRecord):
    camera: list[Camera] = []

    @model_validator(mode='after')
    def name_cameras_by_index(self):
        for index, camera in enumerate(self.camera):
            camera._name = f'camera_{index}'
        return self


class GripperServo(StrictRecord):
    pwm_pin: str | int
    open_pulse_microseconds: float = Field(gt=0)
    closed_pulse_microseconds: float = Field(gt=0)


class LiftMotor(StrictRecord):
    serial_number: str
    gear_ratio: float = Field(gt=0)
    is_reversed: bool = False
    current_limit_amperes: float = Field(gt=0)
    velocity_limit_radians_per_second: float = Field(gt=0)
    acceleration_limit_radians_per_second_squared: float = Field(gt=0)


class Arm(StrictRecord):
    model: ArmModel
    parent: str = 'base_link'
    xyz: list[float] = [0.0, 0.0, 0.0]
    rpy: list[float] = [0.0, 0.0, 0.0]
    gripper_servo: GripperServo
    lift_motor: LiftMotor | None = None
    _name: str = PrivateAttr('')

    @property
    def name(self):
        return self._name


class Manipulators(StrictRecord):
    arms: list[Arm] = []

    @model_validator(mode='after')
    def name_arms_by_index(self):
        for index, arm in enumerate(self.arms):
            arm._name = f'arm_{index}'
        return self


class Machine(StrictRecord):
    name: str
    system: System = System()
    platform: Platform
    manipulators: Manipulators = Manipulators()
    sensors: Sensors = Sensors()

    @property
    def namespace(self):
        return self.system.namespace


def machine_names(directory=None):
    directory = directory or machines_directory()
    return sorted(path.parent.name for path in directory.glob('*/robot.yaml'))


def load_machine(name, directory=None):
    directory = directory or machines_directory()
    return parse_machine_file(name, directory / name / 'robot.yaml')


def parse_machine_file(name, path):
    if not path.is_file():
        raise MachineError(f'{name} has no robot.yaml')
    mapping = yaml.safe_load(path.read_text()) or {}
    try:
        return Machine.model_validate({'name': name, **mapping})
    except ValidationError as error:
        raise MachineError(f'{name} robot.yaml: {error}') from error
