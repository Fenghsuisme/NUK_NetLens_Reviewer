import unittest

from app.build import newer


class BuildTest(unittest.TestCase):
    def test_newer(self):

        self.assertEquals(newer("1.2", "1.1"), True)

    def test_same(self):
        self.assertEqual(newer("1.0", "1.0"), False)
