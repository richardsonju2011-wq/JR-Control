import unittest
from hid_reports import key_usage,keyboard_report,mouse_report,REPORT_MAP

class Reports(unittest.TestCase):
    def test_keys(self):
        self.assertEqual(key_usage("A"),4)
        self.assertEqual(key_usage("exclam"),30)
        self.assertEqual(key_usage("Control_L"),224)
        self.assertIsNone(key_usage("F12"))
    def test_modifier(self):
        self.assertEqual(keyboard_report([4,225]),bytes([2,0,4,0,0,0,0,0]))
    def test_release(self):
        self.assertEqual(keyboard_report([]),bytes(8))
        self.assertEqual(mouse_report(),bytes(4))
    def test_rollover(self):
        self.assertEqual(keyboard_report(range(4,11)),bytes([0,0]+[1]*6))
    def test_mouse(self):
        self.assertEqual(mouse_report(7,-255,255,-1),bytes([7,129,127,255]))
    def test_report_map(self):
        self.assertIn(bytes([0x85,1]),REPORT_MAP)
        self.assertIn(bytes([0x85,2]),REPORT_MAP)
