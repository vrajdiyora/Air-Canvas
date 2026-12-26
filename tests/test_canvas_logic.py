import unittest
from canvas_logic import gesture_mode, toolbar_index, inside_canvas, smooth


class CanvasLogicTests(unittest.TestCase):
    def test_modes(self):
        self.assertEqual(gesture_mode([0, 1, 0, 0, 0]), "draw")
        self.assertEqual(gesture_mode([1, 1, 1, 0, 0]), "select")
        for fingers in ([], [0, 0, 0, 0, 0], [0, 1, 0, 1, 0], [0, 0, 1, 0, 0]):
            self.assertEqual(gesture_mode(fingers), "idle")

    def test_toolbar(self):
        for index in range(8):
            self.assertEqual(toolbar_index((index * 80, 0)), index)
            self.assertEqual(toolbar_index((index * 80 + 79, 59)), index)
        for point in [(-1, 0), (640, 0), (0, -1), (0, 60)]:
            self.assertIsNone(toolbar_index(point))

    def test_canvas_bounds(self):
        self.assertTrue(inside_canvas((0, 60)))
        self.assertTrue(inside_canvas((639, 479)))
        self.assertFalse(inside_canvas((0, 59)))
        self.assertFalse(inside_canvas((640, 460)))

    def test_smoothing(self):
        self.assertEqual(smooth(None, (30, 40)), (30, 40))
        self.assertEqual(smooth((0, 0), (20, 40)), (13, 26))


if __name__ == "__main__":
    unittest.main()
