import unittest
from patrol.replay import replay
from patrol.report import render


class ReviewArtifacts(unittest.TestCase):
    def test_replay(self):
        stats = replay()
        self.assertEqual(stats['missions'],12)
        self.assertEqual(stats['arrived'],11)
        self.assertGreater(stats['changed'],0)

    def test_html(self):
        page = render()
        self.assertNotIn('DATA',page)
        self.assertIn('crossing',page)
        self.assertNotIn('https://',page)
