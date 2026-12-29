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


from functools import partial
import re

from better_launch.gazebo import GazeboBridge, spawn_image_bridge, spawn_topic_bridge

LUMPED_SENSOR_LINK = 'base_link'
IMAGE_TRANSPORT_BY_STREAM = {'color': 'compressed', 'depth': 'raw'}


def sensor_topic(world_name, model_name, link, sensor, suffix):
    return f'/world/{world_name}/model/{model_name}/link/{link}/sensor/{sensor}/{suffix}'


def resolve_world_name(bl, world):
    with open(bl.find('robot_simulation', f'{world}.sdf', subdir='worlds')) as file:
        match = re.search(r'<world\s+name=[\'"]([^\'"]+)[\'"]', file.read())
    return match.group(1) if match else world


def spawn_stream_image_bridge(image_topic, camera_name, stream):
    spawn_image_bridge(
        image_topic,
        node_name=f'{camera_name}_{stream}_bridge',
        remaps={image_topic: f'sensors/{camera_name}/{stream}/image_raw'},
        params={f'sensors.{camera_name}.{stream}.image_raw.enable_pub_plugins': [
            f'image_transport/{IMAGE_TRANSPORT_BY_STREAM[stream]}']})


def camera_info_bridge(camera_info_topic, camera_name, stream):
    return GazeboBridge(
        camera_info_topic, 'sensor_msgs/msg/CameraInfo', 'gz2ros',
        remaps={camera_info_topic: f'sensors/{camera_name}/{stream}/camera_info'})


def spawn_camera_bridges(bl, machine, world):
    topic = partial(
        sensor_topic, resolve_world_name(bl, world), machine.namespace, LUMPED_SENSOR_LINK)
    for camera in machine.sensors.camera:
        camera_info_topic = topic(camera.name, 'camera_info')
        spawn_topic_bridge(
            camera_info_bridge(camera_info_topic, camera.name, 'color'),
            node_name=f'{camera.name}_color_camera_info_bridge')
        spawn_stream_image_bridge(topic(camera.name, 'image'), camera.name, 'color')
        if camera.has_depth:
            spawn_stream_image_bridge(topic(camera.name, 'depth_image'), camera.name, 'depth')
            spawn_topic_bridge(
                camera_info_bridge(camera_info_topic, camera.name, 'depth'),
                node_name=f'{camera.name}_depth_camera_info_bridge')
            spawn_depth_processing(bl, camera.name)


def spawn_depth_processing(bl, camera_name):
    bl.node(
        package='depth_image_proc',
        executable='point_cloud_xyz_node',
        name=f'{camera_name}_depth_to_point_cloud',
        remaps={
            'image_rect': f'sensors/{camera_name}/depth/image_raw',
            'points': f'sensors/{camera_name}/depth/points',
        })
    bl.node(
        package='robot_simulation',
        executable='depth_preview',
        name=f'{camera_name}_depth_preview',
        remaps={
            'depth/image_raw': f'sensors/{camera_name}/depth/image_raw',
            'depth/image_raw/compressed': f'sensors/{camera_name}/depth/image_raw/compressed',
        })
