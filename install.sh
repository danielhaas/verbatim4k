#!/bin/bash
# Install the Verbatim15 4K EDID override
# Run as root or with sudo

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Installing Verbatim15 4K EDID fix..."

# Install patched EDID firmware
mkdir -p /lib/firmware/edid
cp "$SCRIPT_DIR/edid-patched.bin" /lib/firmware/edid/verbatim15-4k.bin
echo "  Installed patched EDID to /lib/firmware/edid/verbatim15-4k.bin"

# Install hotplug script
cp "$SCRIPT_DIR/verbatim15-edid-override.sh" /usr/local/bin/verbatim15-edid-override.sh
chmod +x /usr/local/bin/verbatim15-edid-override.sh
echo "  Installed hotplug script to /usr/local/bin/verbatim15-edid-override.sh"

# Install udev rule
cp "$SCRIPT_DIR/99-verbatim15-edid.rules" /etc/udev/rules.d/99-verbatim15-edid.rules
udevadm control --reload-rules
echo "  Installed udev rule and reloaded"

echo ""
echo "Done! Unplug and replug the Verbatim15 4K monitor to activate."
echo "You may need to unplug/replug twice on first use."
echo ""
echo "To uninstall, run: sudo $SCRIPT_DIR/uninstall.sh"
