from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from patrol.camera import CameraReview, scene
from patrol.routes import patrol, yard


class Vision(unittest.TestCase):
    def test_map(self):
        world=yard('boxes')
        xml=ET.fromstring(scene(world,(3,10),0))
        self.assertEqual(len(xml.findall(".//geom[@type='box']")),len(world.obstacles)+4)
        self.assertEqual(xml.find('.//camera').get('name'),'front')

    def test_camera_failure(self):
        with tempfile.TemporaryDirectory() as tmp, patch('patrol.camera.capture',side_effect=RuntimeError):
            viewer=CameraReview(None, Path(tmp)/'images')
            run=patrol('boxes',viewer)
            self.assertEqual(run['trail'],patrol('boxes')['trail'])
            self.assertTrue(viewer.records)
            self.assertTrue(all(r['status']=='camera_unavailable' for r in viewer.records))
