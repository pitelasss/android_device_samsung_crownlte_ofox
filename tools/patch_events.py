#!/usr/bin/env python3
"""Patch minuitwrp/events.cpp for the Note 9 S Pen (TWRP / OrangeFox 12.1).

1. TW_INPUT_BLACKLIST reaches minuitwrp quoted, and EXPAND() keeps the quotes,
   so no name matched (the S Pen DeX pad was seen as a mouse). Redefine it.
2. The S Pen ("sec_e-pen") reports ABS_X/ABS_Y while hovering. minuitwrp has
   no hover concept, so hovering looked like a finger held down: the pen could
   only scroll, never tap. Only pass pen positions while BTN_TOUCH is down and
   send a release when the pen leaves the screen.

usage: patch_events.py path/to/events.cpp path/to/BoardConfig.mk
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
\t\t\tif (!pen_down)
\t\t\t\ttouchReleaseOnNextSynReport = 1;
\t\t\treturn 1;
\t\t}
\t\tif (ev->type == EV_KEY)
\t\t\treturn 1;
\t\tif (ev->type == EV_ABS && !pen_down)
\t\t\treturn 1;
\t\tif (ev->type == EV_SYN && !pen_down && !touchReleaseOnNextSynReport)
\t\t\treturn 1;
\t}

'''
if 'S Pen: ignore hover' not in s:
    if s.count(anchor) != 1:
        sys.exit('events.cpp: anchor not found, S Pen patch NOT applied')
    s = s.replace(anchor, pen + anchor)
    print('S Pen hover patch applied')
open(path, 'w').write(s)
