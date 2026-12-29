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


import cv2
from cv_bridge import CvBridge
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import CompressedImage, Image

MILLIMETERS_PER_METER = 1000.0
MAX_UNSIGNED_BYTE = 255.0


def depth_preview_jpeg(depth_meters, max_preview_depth_millimeters, jpeg_quality):
    depth_millimeters = np.nan_to_num(
        depth_meters * MILLIMETERS_PER_METER, nan=0.0, posinf=0.0, neginf=0.0)
    depth_bytes = cv2.convertScaleAbs(
        depth_millimeters, alpha=MAX_UNSIGNED_BYTE / max_preview_depth_millimeters)
    is_encoded, jpeg = cv2.imencode(
        '.jpg', cv2.applyColorMap(depth_bytes, cv2.COLORMAP_JET),
        [cv2.IMWRITE_JPEG_QUALITY, jpeg_quality])
    if not is_encoded:
        raise RuntimeError('jpeg encoding failed')
    return jpeg.tobytes()


class DepthPreview(Node):
    def __init__(self):
        super().__init__('depth_preview')
        # Matches the orbbec_gemini_335l driver's depth/image_raw/compressed preview.
        self.max_preview_depth_millimeters = self.declare_parameter(
            'max_preview_depth_millimeters', 8000.0).value
        self.jpeg_quality = self.declare_parameter('jpeg_quality', 80).value
        self.bridge = CvBridge()
        self.preview_publisher = self.create_publisher(
            CompressedImage, 'depth/image_raw/compressed', qos_profile_sensor_data)
        self.create_subscription(
            Image, 'depth/image_raw', self.on_depth, qos_profile_sensor_data)

    def on_depth(self, depth_message):
        if self.preview_publisher.get_subscription_count() == 0:
            return
        preview = CompressedImage()
        preview.header = depth_message.header
        preview.format = 'jpeg'
        preview.data = depth_preview_jpeg(
            self.bridge.imgmsg_to_cv2(depth_message, desired_encoding='32FC1'),
            self.max_preview_depth_millimeters, self.jpeg_quality)
        self.preview_publisher.publish(preview)


def main():
    rclpy.init()
    node = DepthPreview()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
