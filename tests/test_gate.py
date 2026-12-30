import unittest
from patrol.gate import choose
from patrol.review import Review
from patrol.routes import patrol


class Gate(unittest.TestCase):
    def setUp(self):
        self.rows = [[5,.18,1,.3],[5.1,.31,1.1,-.3]]
        self.reply = dict(seq=2,letter='B',scores=[.1,.8,.05])

    def pick(self, elapsed=.1, **kw):
        return choose(self.rows,0,dict(self.reply, **kw),2,elapsed)

    def test_preference(self):
        self.assertEqual(self.pick(), (1,'changed'))

    def test_timeout(self):
        for t in (-1,2.501,float('nan')):
            self.assertEqual(self.pick(t), (0,'timeout'))

    def test_malformed(self):
        for scores in ([0,1], [0,float('nan'),0], [0,True,0], [1,1,0], [0,-1,1], 'B'):
            self.assertEqual(self.pick(scores=scores), (0,'invalid'))
        for letter in ('A','turn left','X',2):
            self.assertEqual(self.pick(letter=letter), (0,'invalid'))

    def test_epoch(self):
        self.assertEqual(self.pick(seq=1), (0,'invalid'))

    def test_abstain(self):
        self.assertEqual(self.pick(scores=[.2,.4,.1]), (0,'abstain'))
        self.assertEqual(self.pick(letter='X',scores=[0,0,.9]), (0,'abstain'))

    def test_dominated(self):
        self.rows[1][1]=.18
        self.assertEqual(self.pick(), (0,'dominated'))

    def test_guard(self):
        for row in ([4,.17,.5,0],[5.61,.4,1,0],[5,.4,1.66,0]):
            self.rows[1]=row
            self.assertEqual(self.pick(), (0,'guard'))

    def test_no_camera(self):
        r = Review('missing','missing')
        self.assertEqual(patrol('boxes',r)['trail'],patrol('boxes')['trail'])
        self.assertEqual([e['status'] for e in r.records],['geometry','unavailable'])
