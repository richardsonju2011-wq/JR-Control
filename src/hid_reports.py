"""Pure Bluetooth HID report encoding; report IDs are carried by GATT descriptors."""
# Six-key rollover keyboard, relative three-button mouse with vertical wheel.
REPORT_MAP=bytes.fromhex(
    "05 01 09 06 A1 01 85 01 05 07 19 E0 29 E7 15 00 25 01 "
    "75 01 95 08 81 02 75 08 95 01 81 01 19 00 29 65 "
    "15 00 25 65 75 08 95 06 81 00 C0 "
    "05 01 09 02 A1 01 85 02 09 01 A1 00 "
    "05 09 19 01 29 03 15 00 25 01 75 01 95 03 81 02 "
    "75 05 95 01 81 01 05 01 09 30 09 31 09 38 "
    "15 81 25 7F 75 08 95 03 81 06 C0 C0")
MODIFIERS={k:i for i,k in enumerate(("Control_L","Shift_L","Alt_L","Super_L","Control_R","Shift_R","Alt_R","Super_R"))}
KEYS={chr(97+i):4+i for i in range(26)}
KEYS.update({str((i+1)%10):30+i for i in range(10)})
KEYS.update({"Return":40,"BackSpace":42,"Tab":43,"space":44,"minus":45,"equal":46,
             "bracketleft":47,"bracketright":48,"backslash":49,"semicolon":51,
             "apostrophe":52,"grave":53,"comma":54,"period":55,"slash":56,
             "Caps_Lock":57,"Print":70,"Scroll_Lock":71,"Pause":72,"Insert":73,
             "Home":74,"Prior":75,"Delete":76,"End":77,"Next":78,"Right":79,
             "Left":80,"Down":81,"Up":82})
KEYS.update({f"F{i}":57+i for i in range(1,12)})
SHIFTED=dict(zip(("exclam","at","numbersign","dollar","percent","asciicircum","ampersand","asterisk","parenleft","parenright","underscore","plus","braceleft","braceright","bar","colon","quotedbl","asciitilde","less","greater","question"),("1","2","3","4","5","6","7","8","9","0","minus","equal","bracketleft","bracketright","backslash","semicolon","apostrophe","grave","comma","period","slash")))

def key_usage(keysym):
    if keysym in MODIFIERS:
        return 224+MODIFIERS[keysym]
    key=SHIFTED.get(keysym,keysym.lower() if len(keysym)==1 else keysym)
    return KEYS.get(key)

def keyboard_report(usages):
    mods=0
    regular=[]
    for usage in sorted(set(usages)):
        if 224<=usage<=231:
            mods|=1<<(usage-224)
        elif 4<=usage<=101:
            regular.append(usage)
    if len(regular)>6:
        regular=[1]*6
    return bytes([mods,0]+regular+[0]*(6-len(regular)))

def mouse_report(buttons=0,dx=0,dy=0,wheel=0):
    return bytes([buttons&7]+[max(-127,min(127,int(x)))&255 for x in (dx,dy,wheel)])
