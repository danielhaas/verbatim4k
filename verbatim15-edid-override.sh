#!/bin/bash
# Apply patched EDID override only when Verbatim15 4K monitor is connected on DP-1.
# Called by udev on DRM hotplug events.

CONNECTOR="card1-DP-1"
EDID_PATH="/sys/class/drm/${CONNECTOR}/edid"
PARAM_PATH="/sys/module/drm/parameters/edid_firmware"
FIRMWARE="edid/verbatim15-4k.bin"

# Only act if DP-1 is connected
status=$(cat "/sys/class/drm/${CONNECTOR}/status" 2>/dev/null)
[ "$status" != "connected" ] && exit 0

# Read raw EDID and check for "Verbatim15 4K" in the display name
# The product name is at a known position in the EDID binary
if xxd -p "$EDID_PATH" 2>/dev/null | grep -qi "56657262617469"; then
    # "Verbati" in hex = 56657262617469
    # Check if override is already set
    current=$(cat "$PARAM_PATH" 2>/dev/null)
    if [ "$current" != "DP-1:${FIRMWARE}" ]; then
        echo "DP-1:${FIRMWARE}" > "$PARAM_PATH"
        logger "verbatim15-edid: Applied EDID override for Verbatim15 4K on DP-1"
    fi
fi
