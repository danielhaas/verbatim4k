#!/usr/bin/env python3
"""Patch the Verbatim15 4K EDID to add intermediate resolutions."""

import struct
import sys

def make_dtd(pixel_clock_mhz, h_active, h_front, h_sync, h_back,
             v_active, v_front, v_sync, v_back, h_mm=344, v_mm=196,
             h_pol=True, v_pol=False):
    """Create an 18-byte EDID Detailed Timing Descriptor."""
    pixel_clock = int(pixel_clock_mhz * 100)  # in 10 kHz units
    h_blank = h_front + h_sync + h_back
    v_blank = v_front + v_sync + v_back

    dtd = bytearray(18)
    # Pixel clock (LSB first, in 10 kHz units)
    dtd[0] = pixel_clock & 0xFF
    dtd[1] = (pixel_clock >> 8) & 0xFF
    # H active / blanking
    dtd[2] = h_active & 0xFF
    dtd[3] = h_blank & 0xFF
    dtd[4] = ((h_active >> 8) & 0x0F) << 4 | ((h_blank >> 8) & 0x0F)
    # V active / blanking
    dtd[5] = v_active & 0xFF
    dtd[6] = v_blank & 0xFF
    dtd[7] = ((v_active >> 8) & 0x0F) << 4 | ((v_blank >> 8) & 0x0F)
    # H front porch / sync
    dtd[8] = h_front & 0xFF
    dtd[9] = h_sync & 0xFF
    # V front porch / sync (lower nibbles)
    dtd[10] = ((v_front & 0x0F) << 4) | (v_sync & 0x0F)
    # Upper bits of front porch / sync
    dtd[11] = ((h_front >> 8) & 0x03) << 6 | ((h_sync >> 8) & 0x03) << 4 | \
              ((v_front >> 4) & 0x03) << 2 | ((v_sync >> 4) & 0x03)
    # Image size
    dtd[12] = h_mm & 0xFF
    dtd[13] = v_mm & 0xFF
    dtd[14] = ((h_mm >> 8) & 0x0F) << 4 | ((v_mm >> 8) & 0x0F)
    # Borders
    dtd[15] = 0
    dtd[16] = 0
    # Flags: non-interlaced, normal display, digital separate sync
    flags = 0x18  # digital separate sync
    if h_pol:
        flags |= 0x02
    if v_pol:
        flags |= 0x04
    dtd[17] = flags

    h_total = h_active + h_blank
    v_total = v_active + v_blank
    refresh = pixel_clock_mhz * 1_000_000 / (h_total * v_total)
    h_freq = pixel_clock_mhz * 1000 / h_total
    print(f"  {h_active}x{v_active} @ {refresh:.2f} Hz, "
          f"H: {h_freq:.2f} kHz, pixel clock: {pixel_clock_mhz} MHz")
    return bytes(dtd)


def fix_checksum(block):
    """Fix the checksum of a 128-byte EDID block."""
    block = bytearray(block)
    block[127] = (256 - sum(block[:127]) % 256) % 256
    return bytes(block)


# Read original EDID
with open("/home/daha/temp/claude/edid-original.bin", "rb") as f:
    edid = bytearray(f.read())

assert len(edid) == 256, f"Expected 256 bytes, got {len(edid)}"

# --- Patch Block 0: Update Range Limits ---
# Range limits descriptor starts at offset 0x6C (byte after the 0xFD tag at 0x6B)
# Offset 0x6E = min H freq (currently 0x91 = 145 kHz, need ~30 kHz)
print("Patching range limits...")
print(f"  Old min H freq: {edid[0x6E]} kHz")
edid[0x6E] = 30  # min H freq = 30 kHz (to allow 2560x1440 etc.)
print(f"  New min H freq: {edid[0x6E]} kHz")

# Fix block 0 checksum
edid[0:128] = fix_checksum(edid[0:128])

# --- Patch Block 1: Add DTDs in unused space ---
# Block 1 has 64 bytes unused starting at offset 0xC0 (file offset)
# That's offset 0x40 within the CTA block
# Current DTD2 ends at ~0xBF, unused space: 0xC0-0xFE (63 bytes + checksum)

print("\nCreating DTDs:")

# 2560x1440@60Hz CVT-RB (Reduced Blanking)
dtd_2560x1440 = make_dtd(
    pixel_clock_mhz=241.50,
    h_active=2560, h_front=48, h_sync=32, h_back=80,
    v_active=1440, v_front=3, v_sync=5, v_back=32,
    h_pol=True, v_pol=False
)

# 2880x1800@60Hz CVT-RB
dtd_2880x1800 = make_dtd(
    pixel_clock_mhz=337.50,
    h_active=2880, h_front=48, h_sync=32, h_back=80,
    v_active=1800, v_front=3, v_sync=5, v_back=42,
    h_pol=True, v_pol=False
)

# 2560x1600@60Hz CVT-RB
dtd_2560x1600 = make_dtd(
    pixel_clock_mhz=268.50,
    h_active=2560, h_front=48, h_sync=32, h_back=80,
    v_active=1600, v_front=3, v_sync=6, v_back=35,
    h_pol=True, v_pol=False
)

# DTD2 spans 0xAD-0xBE (18 bytes). Next DTD starts at 0xBF.
offset = 0xBF
for dtd in [dtd_2560x1440, dtd_2880x1800, dtd_2560x1600]:
    edid[offset:offset+18] = dtd
    offset += 18

# Fix block 1 checksum
edid[128:256] = fix_checksum(edid[128:256])

# Write patched EDID
output = "/home/daha/temp/claude/edid-patched.bin"
with open(output, "wb") as f:
    f.write(edid)

print(f"\nPatched EDID written to {output}")
print("Verify with: edid-decode " + output)
