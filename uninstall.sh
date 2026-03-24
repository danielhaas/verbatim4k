#!/bin/bash
# Uninstall the Verbatim15 4K EDID override
# Run as root or with sudo

set -e

echo "Uninstalling Verbatim15 4K EDID fix..."

# Clear any active override
echo "" > /sys/module/drm/parameters/edid_firmware 2>/dev/null || true

# Remove files
rm -f /etc/udev/rules.d/99-verbatim15-edid.rules
rm -f /usr/local/bin/verbatim15-edid-override.sh
rm -f /lib/firmware/edid/verbatim15-4k.bin

# Reload udev
udevadm control --reload-rules

echo "Done! Unplug and replug the monitor to restore original behavior."
