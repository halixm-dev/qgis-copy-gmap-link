import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add the current directory to sys.path so we can import the plugin
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Mock QGIS before importing the plugin
import tests.qgis_mock

import copy_map_link_plugin
from copy_map_link_plugin import CopyMapLinkPlugin

class TestCoordinateValidation(unittest.TestCase):
    def setUp(self):
        self.iface = MagicMock()
        self.canvas = MagicMock()
        self.iface.mapCanvas.return_value = self.canvas
        self.plugin = CopyMapLinkPlugin(self.iface)

    @patch('copy_map_link_plugin.QgsCoordinateTransform')
    @patch('copy_map_link_plugin.QgsProject')
    def test_invalid_coordinates(self, mock_project, mock_transform_class):
        mock_transform = mock_transform_class.return_value

        # Test cases: (x, y, should_be_invalid)
        test_cases = [
            (float('nan'), 0.0, True),
            (0.0, float('nan'), True),
            (float('inf'), 0.0, True),
            (0.0, float('inf'), True),
            (float('-inf'), 0.0, True),
            (200.0, 0.0, True), # Out of range lon
            (0.0, 100.0, True), # Out of range lat
            (45.0, 45.0, False), # Valid
        ]

        for x, y, invalid in test_cases:
            # Set the global variable
            copy_map_link_plugin.clicked_point_canvas_crs = MagicMock()

            mock_point = MagicMock()
            mock_point.x.return_value = x
            mock_point.y.return_value = y
            mock_transform.transform.return_value = mock_point

            # Reset message bar mock
            self.iface.messageBar().pushMessage.reset_mock()

            # We need to mock self.canvas.mapSettings().destinationCrs().isValid()
            self.canvas.mapSettings().destinationCrs().isValid.return_value = True

            # Run copy_link
            self.plugin.copy_link("http://maps.com/{lat},{lon}")

            if invalid:
                try:
                    self.iface.messageBar().pushMessage.assert_any_call(
                        "Error", "Invalid WGS84 coordinates.", level=unittest.mock.ANY, duration=unittest.mock.ANY
                    )
                except AssertionError:
                    print(f"Failed for coordinates ({x}, {y}). Expected error 'Invalid WGS84 coordinates.' but it was not reported.")
                    print(f"Calls to pushMessage: {self.iface.messageBar().pushMessage.call_args_list}")
                    raise
            else:
                # Should NOT have the error message
                calls = self.iface.messageBar().pushMessage.call_args_list
                error_called = any(call[0][1] == "Invalid WGS84 coordinates." for call in calls)
                self.assertFalse(error_called, f"Expected valid coordinates for ({x}, {y}) but got error")

if __name__ == '__main__':
    unittest.main()
