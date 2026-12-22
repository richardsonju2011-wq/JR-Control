"""Exercise actual D-Bus object declarations in CI, not a mocked Bluetooth radio."""
import os
import unittest
try:
    import ble_hid as hid
    import dbus
except ImportError:
    hid=None

@unittest.skipUnless(hid and os.environ.get("DBUS_SESSION_BUS_ADDRESS"),"requires python-dbus and private test bus")
class BLEContract(unittest.TestCase):
    def test_service_tree(self):
        from dbus.mainloop.glib import DBusGMainLoop
        DBusGMainLoop(set_as_default=True)
        bus=dbus.SessionBus()
        app=hid.Application(bus)
        tree=app.GetManagedObjects()
        self.assertEqual(len(tree),8)
        self.assertEqual(len(app.keyboard.ReadValue({})),8)
        self.assertEqual(len(app.mouse.ReadValue({})),4)
        self.assertEqual([list(obj.value) for obj in app.objects if isinstance(obj,hid.Descriptor)],[[1,1],[2,1]])
        app.keyboard.send(b"\x02\x00\x04\x00\x00\x00\x00\x00")
        self.assertEqual(list(app.keyboard.ReadValue({})),[0]*8)
        for obj in [*app.objects,app]:
            obj.remove_from_connection()
