# Nothing OS 5.0 Global Beta — Infinix Note 30

**Device:** `X6833B` · **Android:** 17

[![Download Single ZIP](https://img.shields.io/badge/Download-Single%20ZIP%20(3.70%20GiB)-FF6600?style=flat&logo=sourceforge&logoColor=white)](https://sourceforge.net/projects/infinix-x6833b-roms/files/NothingOS-5.0/NothingOS5-C5.0-261112-1938-X6833B-Port-r6.zip/download)
[![Latest Release](https://img.shields.io/github/v/release/Rimsovannara/nothingos5_port_infinix_X6833B?style=flat&label=Latest%20Beta&color=d97706)](https://github.com/Rimsovannara/nothingos5_port_infinix_X6833B/releases/latest)
[![Android 17](https://img.shields.io/badge/Android-17-3DDC84?style=flat&logo=android&logoColor=white)](#what-works--known-issues-honest-report)
[![No Root](https://img.shields.io/badge/Root-Not%20Included-blue?style=flat)](#safety-guarantees)

> **Important Notice Before Flashing (Beta):** This build boots cleanly to the Nothing OS 5.0 launcher and Settings with Wi-Fi, Bluetooth, Camera, Fingerprint, and 120 Hz display working, **but Mobile SIM / Cellular RIL does NOT currently work** (Android 17 dropped legacy `IRadio < 1.4` from X6833B's Android 12 vendor). For daily use with SIM calls & mobile data, choose [**OxygenOS 15 Global**](https://github.com/Rimsovannara/oxygenos15_port_infinix_X6833B), [**HyperOS 3 Global**](https://github.com/Rimsovannara/hyperos3_global_port_infinix_X6833B), [**HyperOS 4 China**](https://github.com/Rimsovannara/hyperos4_port_infinix_X6833B), or [**AOSP Custom ROMs Hub (30 ROMs)**](https://github.com/Rimsovannara/aosp_roms_infinix_X6833B).

<details>
<summary>On this page</summary>

- [Easy 1-Click Download](#easy-1-click-download-r6--latest-beta)
- [What Works & Known Issues](#what-works--known-issues-honest-report)
- [Install guide](#beginner-step-by-step-install-guide)
- [Safety Guarantees](#safety-guarantees)
- [All Infinix Note 30](#all-infinix-note-30-x6833b-roms--recoveries-hub)

</details>

## Easy 1-Click Download (`r6` — Latest Beta)

- **Direct Single Flashable ZIP (Recommended — no `.000/.001` merging needed):**
  [**NothingOS5-C5.0-261112-1938-X6833B-Port-r6.zip** (`3.70 GiB`)](https://sourceforge.net/projects/infinix-x6833b-roms/files/NothingOS-5.0/NothingOS5-C5.0-261112-1938-X6833B-Port-r6.zip/download)

- **GitHub Release & SHA-256:** [`experimental-r6`](https://github.com/Rimsovannara/nothingos5_port_infinix_X6833B/releases/latest)
**SHA-256:**

```text
8d3767dfb2d7d89766573eaa85a305e5c1e0f1c5e33cd2e04cb9469e7144a255
```

## What Works & Known Issues (Honest Report)

- **Boot & UI:** Works (`153.4 s` first boot to Setup, Launcher & Settings, `0` crashes/ANRs)
- **Display & Refresh Rate:** Works (`1080×2460 @ 120 / 90 / 60 Hz`, `460 DPI`, 12-bit IPS LCD backlight)
- **Wi-Fi & Bluetooth:** Works
- **Side Fingerprint & Camera HAL:** Works (`0` fingerprint HAL deaths)
- **SIM / Mobile Data (RIL):** **Not Working** (Android 17 dropped stock vendor `IRadio < 1.4`)
- **32-bit Vendor Media Codecs:** Software codecs used (Nothing OS 5.0 is 64-bit-only userspace)

## Beginner Step-by-Step Install Guide

1. Install a compatible custom recovery first: [OrangeFox R12.0 A14](https://github.com/Rimsovannara/ofox_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [TWRP A14](https://github.com/Rimsovannara/recovery_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [PBRP A14](https://github.com/Rimsovannara/pbrp_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [SHRP A14](https://github.com/Rimsovannara/shrp_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [Lineage Recovery A14](https://github.com/Rimsovannara/lineage_recovery_infinix_X6833B/releases/tag/v2.0-A14-240703V808)
2. Download [Download ZIP](https://sourceforge.net/projects/infinix-x6833b-roms/files/NothingOS-5.0/NothingOS5-C5.0-261112-1938-X6833B-Port-r6.zip/download).
3. Boot into Recovery → **Install / Flash** the ZIP directly.
4. Tap **Wipe → Format Data** → type `yes` → **Reboot → System** (~2.5 minutes first boot).

## Safety Guarantees

- Does **not** include root.
- **ONLY** modifies `system`, `product`, and `system_ext` on the active slot — **never touches** `vendor`, `vendor_dlkm`, `odm_dlkm`, `boot`, `vendor_boot`, `proinfo`, or `nvram`.
- Automatically backs up `vbmeta` to `/sdcard/Download/` before patching AVB flags.

## All Infinix Note 30 (`X6833B`) ROMs & Recoveries Hub

<details>
<summary>Browse other ROMs and compatible recoveries</summary>

Looking for another ROM for **Infinix Note 30 (`X6833B`)**? All single flashable ZIPs are hosted on [SourceForge (`infinix-x6833b-roms`)](https://sourceforge.net/projects/infinix-x6833b-roms/files/):

### [**OxygenOS 15 Global**](https://github.com/Rimsovannara/oxygenos15_port_infinix_X6833B)

- **Android:** 15
- **Latest:** `r10`
- **Status on `X6833B`:** Live-verified (`57s` boot, full HW, instant Power key & LCD)
- **Direct Download:** [SourceForge Single ZIP](https://sourceforge.net/projects/infinix-x6833b-roms/files/OxygenOS-15/OxygenOS15-CPH2605_15.0.0.2000_EX01-X6833B-Port-r10.zip/download)

### [**HyperOS 4 China**](https://github.com/Rimsovannara/hyperos4_port_infinix_X6833B)

- **Android:** 17
- **Latest:** `r8`
- **Status on `X6833B`:** Live-verified (locked `120 Hz`, Liquid Glass, full HW)
- **Direct Download:** [SourceForge Single ZIP](https://sourceforge.net/projects/infinix-x6833b-roms/files/HyperOS4-China/HyperOS4-OS4.0.4.0.XOJCNXM-X6833B-Experimental-Port-r8.zip/download)

### [**HyperOS 3 Global**](https://github.com/Rimsovannara/hyperos3_global_port_infinix_X6833B)

- **Android:** 16
- **Latest:** `r3`
- **Status on `X6833B`:** Live-verified (`141s` boot, Global GMS, full HW)
- **Direct Download:** [SourceForge Single ZIP](https://sourceforge.net/projects/infinix-x6833b-roms/files/HyperOS3-Global/HyperOS3-Global-OS3.0.308.0.WNFMIXM-X6833B-Port-r3.zip/download)

### [**AOSP Custom ROMs Hub (30 ROMs)**](https://github.com/Rimsovannara/aosp_roms_infinix_X6833B)

- **Android:** 15–17
- **Latest:** `r7`
- **Status on `X6833B`:** EvoX, crDroid, Infinity-X, PixelOS, RisingOS, DerpFest, RestlessOS, AxionOS, LineageOS & 21 more
- **Direct Download:** [A17](https://sourceforge.net/projects/infinix-x6833b-roms/files/AOSP-Android17/) · [A16](https://sourceforge.net/projects/infinix-x6833b-roms/files/AOSP-Android16/) · [A15](https://sourceforge.net/projects/infinix-x6833b-roms/files/AOSP-Android15/)

### [**Nothing OS 5.0 Global**](https://github.com/Rimsovannara/nothingos5_port_infinix_X6833B)

- **Android:** 17
- **Latest:** `r6`
- **Status on `X6833B`:** Beta (`153s` boot, Wi-Fi/BT/Cam/FP OK; **no SIM RIL**)
- **Direct Download:** [SourceForge Single ZIP](https://sourceforge.net/projects/infinix-x6833b-roms/files/NothingOS-5.0/NothingOS5-C5.0-261112-1938-X6833B-Port-r6.zip/download)

### [**Pyongyang 2407 Modernized**](https://github.com/Rimsovannara/pyongyang2407_port_infinix_X6833B)

- **Android:** 17
- **Latest:** `r2`
- **Status on `X6833B`:** Live-verified (`51s` boot, crDroid 13.1 + 2407 media pack)
- **Direct Download:** [SourceForge Single ZIP](https://sourceforge.net/projects/infinix-x6833b-roms/files/Pyongyang-2407/Pyongyang2407-Modernized-A17-X6833B-r2.zip/download)

**Compatible Android 14 Recoveries:** [OrangeFox R12.0 A14](https://github.com/Rimsovannara/ofox_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [TWRP A14](https://github.com/Rimsovannara/recovery_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [PBRP A14](https://github.com/Rimsovannara/pbrp_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [SHRP A14](https://github.com/Rimsovannara/shrp_device_infinix_X6833B/releases/tag/v2.0-A14-240703V808) · [Lineage Recovery A14](https://github.com/Rimsovannara/lineage_recovery_infinix_X6833B/releases/tag/v2.0-A14-240703V808)

</details>
