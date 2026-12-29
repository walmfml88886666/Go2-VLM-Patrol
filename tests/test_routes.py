import unittest
from patrol.routes import patrol, yard


class Geometry(unittest.TestCase):
    def test_station_order(self):
        for case in ('clear','boxes','closure','crossing'):
            run = patrol(case)
            self.assertEqual(run['arrived'],[(27,10),(27,4),(3,10)])
            self.assertFalse(run['pending'])
            self.assertTrue(yard(case).valid(run['trail']))

    def test_blocked(self):
        run = patrol('sealed')
        self.assertEqual(len(run['pending']),3)
        self.assertEqual(run['meters'],0)

    def test_cart(self):
        run = patrol('crossing')
        self.assertEqual(len(run['decisions']),4)
        self.assertNotIn((14,10),run['trail'])

    def test_index(self):
        self.assertEqual(patrol('boxes',lambda _: (-1,'bad'))['trail'],patrol('boxes')['trail'])
