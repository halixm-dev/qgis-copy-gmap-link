import unittest
from unittest.mock import MagicMock
import sys
import os
import importlib

# Add the parent directory of the current working directory to sys.path
# This allows us to import the current directory as a package.
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
package_name = os.path.basename(root_dir)
parent_dir = os.path.dirname(root_dir)

if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

# Import the mock before importing the plugin
import tests.qgis_mock

class TestFactory(unittest.TestCase):
    def test_class_factory(self):
        """Test that classFactory returns an instance of CopyMapLinkPlugin."""
        # Import the package dynamically
        pkg = importlib.import_module(package_name)

        iface = MagicMock()
        # Mock mapCanvas because CopyMapLinkPlugin.__init__ calls it
        canvas = MagicMock()
        iface.mapCanvas.return_value = canvas

        # Call classFactory
        plugin = pkg.classFactory(iface)

        # Check if plugin is of the correct type
        # We can't easily use isinstance because of the dynamic import,
        # but we can check the class name or its attributes.
        self.assertEqual(plugin.__class__.__name__, 'CopyMapLinkPlugin')
        self.assertEqual(plugin.canvas, canvas)
        self.assertEqual(plugin.plugin_name, "Copy Map Link")

if __name__ == '__main__':
    unittest.main()
