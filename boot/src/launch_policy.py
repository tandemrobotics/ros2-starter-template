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

from better_launch import BetterLaunch

RESPAWN = {'max_respawns': -1, 'respawn_delay': 2.0}
TF_REMAPS = {'/tf': 'tf', '/tf_static': 'tf_static'}
DIAGNOSTICS_REMAPS = {'/diagnostics': 'diagnostics'}


def include(package, launchfile, **arguments):
    BetterLaunch.instance().include(
        package, launchfile, pass_launch_func_args=False, **arguments)


def write_tempfile(text, suffix):
    with tempfile.NamedTemporaryFile('w', suffix=suffix, delete=False) as text_tempfile:
        text_tempfile.write(text)
    return text_tempfile.name
