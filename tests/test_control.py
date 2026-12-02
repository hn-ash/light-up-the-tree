import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'python'))
from control import Control
from test_gestures import scores

class ControlTests(unittest.TestCase):
    def test_manual_mode_expires_to_idle(self):
        c = Control()
        c.manual(3, 10)
        self.assertEqual(c.pattern(19), 3)
        self.assertEqual(c.pattern(20.01), 0)

    def test_switching_to_live_resets_previous_predictions(self):
        c = Control()
        c.live(True)
        for t in [0, .2, .4]:
            c.observe(scores('fist'), t)
        self.assertEqual(c.pattern(.5), 4)
        c.manual(1, 1)
        c.live(True)
        self.assertEqual(c.pattern(1.2), 0)

    def test_predictions_cannot_override_manual_tests(self):
        c = Control()
        c.manual(2, 0)
        for t in [0, .2, .4]:
            c.observe(scores('fist'), t)
        self.assertEqual(c.pattern(.5), 2)

    def test_bad_pattern_cannot_reach_hardware(self):
        c = Control()
        for p in [-1, 5, '3', True, 1.4]:
            with self.assertRaises(ValueError):
                c.manual(p, 0)

    def test_inflight_prediction_from_previous_live_session_is_discarded(self):
        c = Control()
        c.live(True)
        revision = c.state(0)['revision']
        c.live(False)
        c.live(True)
        for t in [0, .2, .4]:
            c.observe(scores('fist'), t, revision)
        self.assertEqual(c.pattern(.5), 0)

if __name__ == '__main__':
    unittest.main()
