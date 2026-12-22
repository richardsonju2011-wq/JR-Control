"""Experimental report-mode HID over GATT. Explicit pairing and one peer only."""
import dbus
import dbus.service
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib
from hid_reports import REPORT_MAP, keyboard_report, mouse_report

BLUEZ="org.bluez"
PROPS="org.freedesktop.DBus.Properties"
OM="org.freedesktop.DBus.ObjectManager"
SVC=BLUEZ+".GattService1"
CHAR=BLUEZ+".GattCharacteristic1"
DESC=BLUEZ+".GattDescriptor1"
ADV=BLUEZ+".LEAdvertisement1"
AGENT=BLUEZ+".Agent1"
DEV=BLUEZ+".Device1"
ADAPTER=BLUEZ+".Adapter1"
ROOT="/org/jrcontrol/hid"

def uuid(short):
    return "0000"+short+"-0000-1000-8000-00805f9b34fb"

def data(value):
    return dbus.Array([dbus.Byte(v) for v in value],signature="y")

class Rejected(dbus.DBusException):
    _dbus_error_name=BLUEZ+".Error.Rejected"

class NotPermitted(dbus.DBusException):
    _dbus_error_name=BLUEZ+".Error.NotPermitted"

class Object(dbus.service.Object):
    def __init__(self,bus,path,interface,properties):
        super().__init__(bus,path)
        self.path=dbus.ObjectPath(path)
        self.interface=interface
        self.properties=properties
    @dbus.service.method(PROPS,in_signature="s",out_signature="a{sv}")
    def GetAll(self,interface):
        if interface!=self.interface:
            return {}
        return self.properties
    @dbus.service.method(PROPS,in_signature="ss",out_signature="v")
    def Get(self,interface,name):
        return self.GetAll(interface)[name]
    @dbus.service.signal(PROPS,signature="sa{sv}as")
    def PropertiesChanged(self,interface,changed,invalidated):
        pass

class Service(Object):
    def __init__(self,bus):
        super().__init__(bus,ROOT+"/service",SVC,{"UUID":uuid("1812"),"Primary":dbus.Boolean(True)})

class Characteristic(Object):
    def __init__(self,bus,service,index,short,flags,value=b""):
        super().__init__(bus,str(service.path)+"/char"+str(index),CHAR,
                         {"UUID":uuid(short),"Service":service.path,"Flags":dbus.Array(flags,signature="s")})
        self.value=value
        self.notifying=False
    @dbus.service.method(CHAR,in_signature="a{sv}",out_signature="ay")
    def ReadValue(self,options):
        value=bytes(len(self.value)) if "notify" in self.properties["Flags"] else self.value
        return data(value[int(options.get("offset",0)):])
    @dbus.service.method(CHAR,in_signature="aya{sv}",out_signature="")
    def WriteValue(self,value,options):
        if "write-without-response" not in self.properties["Flags"]:
            raise NotPermitted("Read-only")
        if len(value)!=1 or int(value[0]) not in (0,1):
            raise NotPermitted("Invalid HID control value")
        self.value=bytes(value)
    @dbus.service.method(CHAR,in_signature="",out_signature="")
    def StartNotify(self):
        if "notify" not in self.properties["Flags"]:
            raise NotPermitted("Not a report characteristic")
        self.notifying=True
        self.PropertiesChanged(CHAR,{"Notifying":dbus.Boolean(True)},[])
    @dbus.service.method(CHAR,in_signature="",out_signature="")
    def StopNotify(self):
        self.notifying=False
        self.PropertiesChanged(CHAR,{"Notifying":dbus.Boolean(False)},[])
    def send(self,value):
        self.value=value
        if self.notifying:
            self.PropertiesChanged(CHAR,{"Value":data(value)},[])

class Descriptor(Object):
    def __init__(self,bus,char,report_id):
        super().__init__(bus,str(char.path)+"/ref",DESC,{"UUID":uuid("2908"),"Characteristic":char.path,"Flags":dbus.Array(["read","encrypt-read"],signature="s")})
        self.value=bytes((report_id,1))
    @dbus.service.method(DESC,in_signature="a{sv}",out_signature="ay")
    def ReadValue(self,options):
        return data(self.value[int(options.get("offset",0)):])

class Application(dbus.service.Object):
    def __init__(self,bus):
        super().__init__(bus,ROOT)
        svc=Service(bus)
        self.keyboard=Characteristic(bus,svc,0,"2a4d",["read","encrypt-read","notify"],keyboard_report([]))
        self.mouse=Characteristic(bus,svc,1,"2a4d",["read","encrypt-read","notify"],mouse_report())
        self.objects=[svc,self.keyboard,self.mouse,Descriptor(bus,self.keyboard,1),Descriptor(bus,self.mouse,2),
                      Characteristic(bus,svc,2,"2a4a",["read"],bytes.fromhex("11 01 00 02")),
                      Characteristic(bus,svc,3,"2a4b",["read"],REPORT_MAP),
                      Characteristic(bus,svc,4,"2a4c",["write-without-response","encrypt-write"],b"\x00")]
    @dbus.service.method(OM,out_signature="a{oa{sa{sv}}}")
    def GetManagedObjects(self):
        return {obj.path:{obj.interface:obj.properties} for obj in self.objects}

class Advertisement(Object):
    def __init__(self,bus):
        super().__init__(bus,ROOT+"/advertisement",ADV,
                         {"Type":"peripheral","ServiceUUIDs":dbus.Array([uuid("1812")],signature="s"),
                          "LocalName":"JR Control","Appearance":dbus.UInt16(0x03c1)})
    @dbus.service.method(ADV,in_signature="",out_signature="")
    def Release(self):
        pass

class Agent(dbus.service.Object):
    def __init__(self,bus,approve,display):
        super().__init__(bus,ROOT+"/agent")
        self.approve=approve
        self.display=display
    @dbus.service.method(AGENT,in_signature="ou",out_signature="")
    def RequestConfirmation(self,device,passkey):
        if not self.approve(str(device),f"Confirm matching Bluetooth code {int(passkey):06d}"):
            raise Rejected("Not approved")
    @dbus.service.method(AGENT,in_signature="o",out_signature="")
    def RequestAuthorization(self,device):
        if not self.approve(str(device),"Allow Bluetooth pairing?"):
            raise Rejected("Not approved")
    @dbus.service.method(AGENT,in_signature="os",out_signature="")
    def AuthorizeService(self,device,service_uuid):
        if str(service_uuid).lower()!=uuid("1812") or not self.approve(str(device),"Authorize keyboard and mouse service?"):
            raise Rejected("Not approved")
    @dbus.service.method(AGENT,in_signature="ouq",out_signature="")
    def DisplayPasskey(self,device,passkey,entered):
        self.display(f"Bluetooth pairing code: {int(passkey):06d}")
    @dbus.service.method(AGENT,in_signature="o",out_signature="u")
    def RequestPasskey(self,device):
        raise Rejected("Use numeric comparison pairing")
    @dbus.service.method(AGENT,in_signature="",out_signature="")
    def Cancel(self):
        self.display("Pairing cancelled")
    @dbus.service.method(AGENT,in_signature="",out_signature="")
    def Release(self):
        pass

class Peripheral:
    def __init__(self,approve,display):
        DBusGMainLoop(set_as_default=True)
        self.bus=dbus.SystemBus()
        self.display=display
        self.om=dbus.Interface(self.bus.get_object(BLUEZ,"/"),OM)
        managed=self.om.GetManagedObjects()
        paths=[p for p,i in managed.items() if BLUEZ+".GattManager1" in i and BLUEZ+".LEAdvertisingManager1" in i and ADAPTER in i]
        if not paths:
            raise RuntimeError("No controller exposing GATT and LE advertising")
        self.path=paths[0]
        obj=self.bus.get_object(BLUEZ,self.path)
        self.gatt=dbus.Interface(obj,BLUEZ+".GattManager1")
        self.advert=dbus.Interface(obj,BLUEZ+".LEAdvertisingManager1")
        self.props=dbus.Interface(obj,PROPS)
        self.agent_manager=dbus.Interface(self.bus.get_object(BLUEZ,"/org/bluez"),BLUEZ+".AgentManager1")
        self.pairable_before=self.props.Get(ADAPTER,"Pairable")
        self.powered_before=self.props.Get(ADAPTER,"Powered")
        self.app=Application(self.bus)
        self.ad=Advertisement(self.bus)
        self.agent=Agent(self.bus,approve,display)
        self.ready=False
        self.closed=False
        self.authorized=None
        try:
            if not self.powered_before:
                self.props.Set(ADAPTER,"Powered",dbus.Boolean(True))
            self.agent_manager.RegisterAgent(ROOT+"/agent","DisplayYesNo")
            self.agent_manager.RequestDefaultAgent(ROOT+"/agent")
            self.props.Set(ADAPTER,"Pairable",dbus.Boolean(True))
            self.gatt.RegisterApplication(ROOT,{},reply_handler=self.register_ad,error_handler=self.error)
        except Exception:
            self.close()
            raise
    def register_ad(self):
        if not self.closed:
            self.advert.RegisterAdvertisement(self.ad.path,{},reply_handler=self.started,error_handler=self.error)
    def started(self):
        self.ready=True
        self.display("Advertising JR Control — pair on your receiving device")
    def error(self,error):
        self.display(f"Bluetooth registration failed: {error}")
        self.close()
    def peers(self):
        devices=self.om.GetManagedObjects()
        return [(str(p),str(i[DEV].get("Alias","Bluetooth device")),bool(i[DEV].get("Paired"))) for p,i in devices.items()
                if DEV in i and str(p).startswith(str(self.path)+"/") and i[DEV].get("Connected")]
    def select_peer(self):
        peers=self.peers()
        if len(peers)!=1 or not peers[0][2]:
            raise RuntimeError("Connect exactly one paired receiving device")
        if not self.ready or not (self.app.keyboard.notifying or self.app.mouse.notifying):
            raise RuntimeError("Waiting for receiver to subscribe to HID reports")
        self.authorized=peers[0][0]
        self.props.Set(ADAPTER,"Pairable",dbus.Boolean(False))
        return peers[0][1]
    def can_send(self):
        if self.closed or not self.authorized:
            return False
        peers=self.peers()
        return len(peers)==1 and self.authorized==peers[0][0] and peers[0][2]
    def send(self,keyboard=None,mouse=None):
        if not self.can_send():
            return False
        if keyboard is not None:
            self.app.keyboard.send(keyboard)
        if mouse is not None:
            self.app.mouse.send(mouse)
        return True
    def release(self):
        self.send(keyboard=keyboard_report([]),mouse=mouse_report())
        self.authorized=None
    def close(self):
        if self.closed:
            return
        try: self.release()
        except Exception: pass
        self.closed=True
        self.ready=False
        for fn,args in ((self.advert.UnregisterAdvertisement,(self.ad.path,)),(self.gatt.UnregisterApplication,(ROOT,)),
                        (self.agent_manager.UnregisterAgent,(ROOT+"/agent",)),(self.props.Set,(ADAPTER,"Pairable",self.pairable_before))):
            try: fn(*args)
            except Exception: pass
        if not self.powered_before:
            try: self.props.Set(ADAPTER,"Powered",dbus.Boolean(False))
            except Exception: pass
        for obj in [self.agent,self.ad,*self.app.objects,self.app]:
            try: obj.remove_from_connection()
            except Exception: pass

def pump():
    context=GLib.MainContext.default()
    for _ in range(32):
        if not context.pending():
            break
        context.iteration(False)
