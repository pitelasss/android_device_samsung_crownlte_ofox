#!/usr/bin/env python3
"""Patch minuitwrp/events.cpp for the Note 9 S Pen (TWRP / OrangeFox 12.1).

1. TW_INPUT_BLACKLIST reaches minuitwrp quoted, and EXPAND() keeps the quotes,
   so no name matched (the S Pen DeX pad was seen as a mouse). Redefine it.
2. The S Pen ("sec_e-pen") reports ABS_X/ABS_Y while hovering. minuitwrp has
   no hover concept, so hovering looked like a finger held down: the pen could
   only scroll, never tap. Only pass pen positions while BTN_TOUCH is down and
   send a release when the pen leaves the screen. Once the touchscreen has
   sent ABS_MT_TRACKING_ID -1, minuitwrp only accepts a release marked "2",
   so the pen release uses the same mode (otherwise the pen stayed pressed).
3. gui.cpp (optional third argument): tap to wake. When the screen is off a
   touch on the panel turns it back on (the lock overlay takes that touch).

usage: patch_events.py events.cpp BoardConfig.mk [gui.cpp]
"""
import re
import sys

path, board = sys.argv[1], sys.argv[2]
s = open(path).read()

m = re.search(r'^TW_INPUT_BLACKLIST\s*:=\s*"(.*)"', open(board).read(), re.M)
if m and 'define TW_INPUT_BLACKLIST' not in s:
    # BoardConfig uses spaces (a \\x0a there breaks soong.variables); minuitwrp splits on newline
    bl = '\\x0a'.join(m.group(1).split())
    # soong passes it quoted (-DTW_INPUT_BLACKLIST="..."), and EXPAND() then keeps the
    # quotes inside the string, so no device name ever matched: redefine it unquoted.
    s = '#undef TW_INPUT_BLACKLIST\n#define TW_INPUT_BLACKLIST %s\n' % bl + s
    print('blacklist:', m.group(1))

anchor = ('\t// Handle keyboard events, value of 1 indicates key down, 0 indicates key up\n'
          '\tif (ev->type == EV_KEY) {\n\t\treturn 0;\n\t}\n')
pen = '''\t// S Pen: ignore hover, only track the pen while it touches the screen
\tif (strcmp(e->deviceName, "sec_e-pen") == 0) {
\t\tstatic int pen_down = 0;
\t\tif (ev->type == EV_KEY && ev->code == BTN_TOUCH) {
\t\t\tpen_down = ev->value;
\t\t\tif (pen_down) {
\t\t\t\t// the kernel only sends X/Y when they change: a tap without
\t\t\t\t// movement has none, so use the last hover position
\t\t\t\te->p.synced |= 0x03;
\t\t\t\tlastWasSynReport = 0;
\t\t\t} else
\t\t\t\ttouchReleaseOnNextSynReport = use_tracking_id_negative_as_touch_release ? 2 : 1;
\t\t\treturn 1;
\t\t}
\t\tif (ev->type == EV_KEY)
\t\t\treturn 1;
\t\tif (ev->type == EV_ABS && !pen_down) {
\t\t\t// hovering: remember where the pen is, but do not touch
\t\t\tif (ev->code == ABS_X)
\t\t\t\te->p.x = ev->value;
\t\t\telse if (ev->code == ABS_Y)
\t\t\t\te->p.y = ev->value;
\t\t\treturn 1;
\t\t}
\t\tif (ev->type == EV_ABS && ev->code != ABS_X && ev->code != ABS_Y) {
\t\t\t// pressure/tilt only: not a release
\t\t\tlastWasSynReport = 0;
\t\t\treturn 1;
\t\t}
\t\tif (ev->type == EV_SYN && !pen_down && !touchReleaseOnNextSynReport)
\t\t\treturn 1;
\t}

'''
if 'S Pen: ignore hover' not in s:  # applied once per fresh checkout
    if s.count(anchor) != 1:
        sys.exit('events.cpp: anchor not found, S Pen patch NOT applied')
    s = s.replace(anchor, pen + anchor)
    print('S Pen hover patch applied')
open(path, 'w').write(s)

if len(sys.argv) > 3:
    gpath = sys.argv[3]
    g = open(gpath).read()
    ganchor = '#ifndef TW_NO_SCREEN_BLANK\n\tif (!blankTimer.isScreenOff()) {\n'
    wake = ('\t// Tap to wake: a touch on the panel turns the screen back on\n'
            '\tif (blankTimer.isScreenOff() && ev.type == EV_ABS && ev.code != 0)\n'
            '\t\tblankTimer.resetTimerAndUnblank();\n\n')
    if 'Tap to wake' not in g:
        if g.count(ganchor) != 1:
            print('WARNING: gui.cpp anchor not found, tap to wake NOT applied')
        else:
            g = g.replace(ganchor, wake + ganchor)
            open(gpath, 'w').write(g)
            print('tap to wake patch applied')
