# Nothing OS 5.0 Global (Android 17) Port for Infinix Note 30 (`X6833B`)

Automated GitHub Actions porting pipeline that builds a clean **Nothing OS 5.0 Global (`Pacman_C5.0-261112-1938` / Android 17)** recovery-flashable dynamic-partition ROM for the **Infinix Note 30 (`X6833B`, MediaTek Helio G99 `MT6789`)**, ported from **Nothing Phone (2a)** (`Pacman`, MediaTek) using [Nothing Archive](https://github.com/spike0en/nothing_archive).

> **1-Click Single Flashable ZIP (SourceForge Global Mirrors):**
> [Download from SourceForge (`NothingOS-5.0/`)](https://sourceforge.net/projects/hyperos4-infinix-x6833b/files/NothingOS-5.0/)

> **Status:** Automated CI build with full EROFS permission, SELinux context, SHA-256, and super partition budget verification. Hardware testing on `X6833B` is recommended after backing up your data. Does **not** include root (preserves any existing KernelSU-Next / Magisk on `boot`).

---

## Key Features & Android 17 on Linux 5.10 Fixes

- **Cleanest Android 17 MediaTek Port**: Nothing Phone (2a) uses a pure 3-partition dynamic layout (`system`, `product`, `system_ext`) with zero bloatware, full Global Google Play / GMS, Nothing Launcher, Widgets, Weather, Gallery, Recorder, and Dot Matrix typography.
- **Linux `5.10` Android 17 Binary & Init Patches**:
  - 64-bit & 32-bit `libutils.so` binary patch (`epoll_pwait2` → `epoll_pwait` trampoline).
  - HWC 2.3 `libsurfaceflinger.so` binary patch (`HidlComposer::getDisplayConnectionType`).
  - Linux `5.10` BPF / `apexd` non-blocking init shims + `VNDK 31` VINTF registration.
- **Champion 120 Hz Helio G99 Smoothness Stack**:
  - Native **Skia Vulkan HWUI** (`ro.hwui.use_vulkan=true`, `debug.hwui.renderer=skiavk`) + `SkiaGL` RenderEngine with single-pass **`Kawase` blur**.
  - Tuned 120 Hz SurfaceFlinger (`2 ms` HWC min, `11.1 / 13.8–16.6 ms` durations, `acquired_buffers=4`, `has_wide_color_display=false`, `vendor.debug.sf.cpupolicy=0`).
  - Mali-G57 MC2 GED fast GPU DVFS, MediaTek FPSGO 120 Hz rescue (`thrm_temp_th=75°C`), `6 ms` CFS preemption, EAS `uclamp` (`display=35%`, `foreground=15%`, `rt=360`), lockless UFS `none`, USAP Zygote pool, and LITTLE-core `dex2oat` isolation.
- **X6833B Display & Side-FP Fixes**:
  - Signed `X6833BFrameworkResOverlay.apk` (12-bit IPS LCD backlight + exact auto-brightness curve + OLED AOD disabled).
  - Removes Pacman UDFPS/UWB/MT6886 hardware-conflict overlays cleanly.

---

## Flashing Instructions

1. Download the single `.zip` from [SourceForge (`NothingOS-5.0/`)](https://sourceforge.net/projects/hyperos4-infinix-x6833b/files/NothingOS-5.0/) (or GitHub Releases).
2. Boot into **OrangeFox, TWRP, PBRP, or SHRP** recovery.
3. Flash the ZIP directly.
4. **First install / coming from another ROM:** go to **Wipe → Format Data** → type `yes`.
5. Tap **Reboot → System**.

### Safety Guarantees

- **ONLY** resizes and flashes `system`, `product`, and `system_ext` on the active slot.
- **NEVER** modifies `vendor`, `vendor_dlkm`, `odm_dlkm`, `boot` (root preserved), `vendor_boot` (recovery preserved), `proinfo`, or `nvram`.
- Automatically backs up `vbmeta` to `/sdcard/Download/vbmeta<slot>_backup_before_nothingos5.img` before disabling AVB flags.

## Credits
- Firmware partition archives provided by [spike0en/nothing_archive](https://github.com/spike0en/nothing_archive).
