# Verbatim15 4K EDID Fix

The Verbatim15 4K portable USB-C monitor (RTK, model "Verbatim15 4K") only advertises two resolutions in its EDID: **3840x2160** and **1920x1080**. There are no intermediate resolutions, which is a problem when mirroring displays — you're stuck at 1080p because most laptops can't output 4K natively.

This project patches the monitor's EDID to add intermediate resolutions, and automatically applies the fix via a udev rule whenever the monitor is plugged in.

## Added resolutions

| Resolution | Refresh rate | Pixel clock | Use case |
|------------|-------------|-------------|----------|
| 2560x1440 | 60 Hz | 241.5 MHz | Common 1440p, good for mirroring |
| 2880x1800 | 60 Hz | 337.5 MHz | Matches Retina laptop panels |
| 2560x1600 | 60 Hz | 268.5 MHz | 16:10 variant |

All use CVT Reduced Blanking timings to stay within the monitor's 700 MHz max pixel clock.

## How it works

1. A patched EDID binary is placed in `/lib/firmware/edid/`
2. A udev rule triggers on display hotplug events
3. A script checks if the connected monitor is the Verbatim15 4K (by reading the EDID for the product name)
4. If matched, it sets the kernel's `drm.edid_firmware` parameter to use the patched EDID
5. On the next replug, the GPU reads the patched EDID and offers the new resolutions

The fix only applies to the Verbatim15 — other monitors connected to the same port are not affected.

## Requirements

- Linux with kernel 4.15+ (for runtime `drm.edid_firmware` support)
- GNOME/Wayland or any desktop environment
- `xxd` (usually pre-installed, part of `vim-common`)

## Install

```bash
git clone <this-repo>
cd verbatim15-edid-fix
sudo bash install.sh
```

Then unplug and replug the monitor. You may need to replug twice on first use (once to trigger the override, once for it to take effect).

## Uninstall

```bash
sudo bash uninstall.sh
```

## Manual / one-time use

If you don't want the udev rule and prefer to apply the fix manually:

```bash
sudo mkdir -p /lib/firmware/edid
sudo cp edid-patched.bin /lib/firmware/edid/verbatim15-4k.bin
echo "DP-1:edid/verbatim15-4k.bin" | sudo tee /sys/module/drm/parameters/edid_firmware
```

Then unplug and replug the monitor. The override is cleared on reboot.

Replace `DP-1` with your connector name (check with `xrandr --listmonitors` or `ls /sys/class/drm/`).

## Adapting for other monitors

The `patch_edid.py` script can be adapted for other monitors with limited EDID entries:

1. Dump your monitor's EDID:
   ```bash
   cp /sys/class/drm/card1-DP-1/edid edid-original.bin
   edid-decode edid-original.bin  # inspect it
   ```

2. Edit `patch_edid.py` to adjust:
   - The resolutions/timings in the `make_dtd()` calls
   - The file offset where DTDs are written (depends on your EDID structure — look for unused space in the CTA extension block)
   - The range limits if needed

3. Update `verbatim15-edid-override.sh` to match your monitor's name in the EDID

4. Run `python3 patch_edid.py` and verify with `edid-decode edid-patched.bin`

## Files

| File | Description |
|------|-------------|
| `edid-original.bin` | Original unmodified EDID dump from the monitor |
| `edid-patched.bin` | Patched EDID with added resolutions |
| `patch_edid.py` | Script that generates the patched EDID |
| `verbatim15-edid-override.sh` | Hotplug script that applies the override |
| `99-verbatim15-edid.rules` | udev rule that triggers on display hotplug |
| `install.sh` | Installer |
| `uninstall.sh` | Uninstaller |

## Troubleshooting

**Monitor shows black screen at new resolution:**
The monitor's scaler doesn't support the mode. Switch back in GNOME settings or unplug/replug to reset.

**New resolutions don't appear after replug:**
Try replugging a second time. Check if the override is set:
```bash
cat /sys/module/drm/parameters/edid_firmware
```

**udev rule doesn't fire:**
Check your DRM card name — it might be `card0` instead of `card1`:
```bash
ls /sys/class/drm/
```
Edit `99-verbatim15-edid.rules` accordingly.

**Override affects other monitors:**
The script checks for the "Verbatim" name in the EDID before applying. If you have another monitor with "Verbatim" in its name, edit the hex pattern in `verbatim15-edid-override.sh`.

## License

Public domain. Do whatever you want with it.
