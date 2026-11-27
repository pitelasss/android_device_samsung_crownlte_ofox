#!/usr/bin/env python3
# Repacks a TWRP recovery image (Android boot header v0/v1/v2) into the Samsung
# Exynos 9810 format: header v0 with the DTBH device tree in the "dt" slot,
# followed by SEANDROIDENFORCE. Optionally replaces the kernel (F/N variants).
#   twrp_repack.py <input.img> <kernel Image or -> <dtb.img> <output.img> [board] [max_size]
import hashlib, struct, sys

if len(sys.argv) < 5:
    sys.exit('usage: twrp_repack.py <input.img> <kernel|-> <dtb.img> <output.img> [board] [max_size]')
src, kpath, dtb_path, out = sys.argv[1:5]
board = sys.argv[5] if len(sys.argv) > 5 else ''
max_size = int(sys.argv[6]) if len(sys.argv) > 6 else 67108864

d = open(src, 'rb').read()
if d[:8] != b'ANDROID!':
    sys.exit('ERROR: %s is not an Android boot image' % src)
ksize, kaddr, rsize, raddr, ssize, saddr, taddr, page, hver = struct.unpack('<9I', d[8:44])
if hver > 2:
    sys.exit('ERROR: header_version %d not supported' % hver)
cmdline = d[64:64 + 512].split(b'\0')[0]
pad = lambda n: (n + page - 1) // page * page
kernel = d[page:page + ksize]
ramdisk = d[page + pad(ksize):page + pad(ksize) + rsize]
if kpath != '-':
    kernel = open(kpath, 'rb').read()
if ramdisk[:2] != b'\x1f\x8b':
    sys.exit('ERROR: ramdisk is not gzip (the DS-ACK kernel only unpacks gzip).')
if kernel[56:60] != b'ARMd':
    sys.exit('ERROR: kernel without arm64 header')
dt = open(dtb_path, 'rb').read()
if dt[:4] != b'DTBH':
    sys.exit('ERROR: %s is not a Samsung DTB (DTBH)' % dtb_path)

BASE, PAGE = 0x10000000, 2048
p = lambda b: b + b'\0' * (-len(b) % PAGE)
sha = hashlib.sha1()
for x in (kernel, ramdisk, b'', dt):
    sha.update(x); sha.update(struct.pack('<I', len(x)))
hdr = struct.pack('<8s10I16s512s32s1024s', b'ANDROID!',
    len(kernel), BASE + 0x8000, len(ramdisk), BASE + 0x01000000,
    0, BASE + 0x00f00000, BASE + 0x100, PAGE, len(dt), 0,
    board.encode(), cmdline, sha.digest().ljust(32, b'\0'), b'')
img = p(hdr) + p(kernel) + p(ramdisk) + p(dt) + b'SEANDROIDENFORCE'
open(out, 'wb').write(img)
print('repack OK: %s  %d bytes (kernel %d, ramdisk %d gzip, dt %d), cmdline=%r'
      % (out, len(img), len(kernel), len(ramdisk), len(dt), cmdline.decode()))
if len(img) > max_size:
    sys.exit('ERROR: image is %d bytes, larger than the partition (%d)' % (len(img), max_size))
