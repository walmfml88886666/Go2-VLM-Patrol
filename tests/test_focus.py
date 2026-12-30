import random
import unittest
from unittest.mock import patch
from patrol.camera import CameraReview
from patrol.compare import replay
from patrol.focus import shortlist
from patrol.gate import choose
from patrol.review import Review


class Focus(unittest.TestCase):
    def test_recorded(self):
        self.assertEqual(replay(), dict(missions=14, arrived=13, contacts=0,
                                        geometry=7, calls=7, changed=6, confirmed=1))

    def test_no_camera_or_loading(self):
        reviewer = CameraReview.__new__(CameraReview)
        Review.__init__(reviewer, 'unused', 'unused')
        with patch('patrol.camera.capture', side_effect=AssertionError):
            self.assertEqual(reviewer.at_pose(None, None, 0, [[1,.3,0,0],[2,.4,0,0]]),
                             (0,'geometry'))
        self.assertEqual(reviewer.seq, 1)
        self.assertEqual(reviewer.model, 'unused')

    def test_original_index(self):
        self.assertEqual(shortlist([[5,.2,1,0],[7,.4,1,0],[5.2,.4,1,0]]), [0,2])

    def test_all_eligible_options_preserved(self):
        rng = random.Random(43)
        for _ in range(500):
            rows = [[rng.uniform(2,6),rng.uniform(.1,.4),rng.random(),0] for _ in range(4)]
            baseline = rng.randrange(4)
            for i in range(4):
                reply = dict(seq=1, letter='ABCD'[i], scores=[int(i==j) for j in range(5)])
                self.assertEqual(i in shortlist(rows,baseline),
                                 choose(rows,baseline,reply,1,.5)[0] == i)

    def test_filtered_reply_remaps_to_third_candidate(self):
        from unittest.mock import MagicMock
        import sys
        import types
        image = MagicMock()
        model = MagicMock()
        model.rank.return_value = dict(letter='B', scores=[.08,.9,.01])
        reviewer = Review(model, 'unused')
        rows = [[5,.2,1,0],[7,.4,1,0],[5.2,.4,1,0]]
        with patch.dict(sys.modules, {'PIL': types.SimpleNamespace(Image=image)}):
            self.assertEqual(reviewer(rows), (2,'changed'))
        self.assertEqual(model.rank.call_args.args[1], [rows[0],rows[2]])
